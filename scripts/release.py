#!/usr/bin/env python3
"""Cut a docformatter release.

The usual sequence is:

1. ``python scripts/release.py status`` to see what has been merged since the
   last release and the suggested next version.
2. ``python scripts/release.py prepare`` to create and push the
   ``release/vX.Y.Z`` branch.  Give it a version to override the suggested one.
   Open the pull request from the link it prints.
3. Review and merge the pull request.  The ``do-release.yml`` workflow then
   creates the tag and the GitHub release, and uploads the packages to PyPI.
   The upload may wait for approval on the workflow's page.

If the workflow cannot upload to PyPI, ``python scripts/release.py publish X.Y.Z``
builds from the tag and uploads from this computer instead.

The ``check`` and ``notes`` commands are used by the ``do-release.yml`` workflow.
Only the standard library is needed, except that ``publish`` calls poetry and
twine.
"""

# Standard Library Imports
import argparse
import datetime
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from http import HTTPStatus
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/PyCQA/docformatter"
PYPI_URL = "https://pypi.org/pypi/docformatter"
MAIN_BRANCH = "master"
CHANGELOG = "CHANGELOG.md"

# Every file that holds the version, with the text that precedes it.
VERSION_FILES = {
    "pyproject.toml": "version",
    "src/docformatter/__pkginfo__.py": "__version__",
    "docs/source/conf.py": "release",
}

# Commits that are never worth listing in the changelog.
NOISE = re.compile(
    r"chore: update (AUTHORS\.rst|CHANGELOG\.md)"
    r"|(chore|build)\(deps(-dev)?\)"
    r"|(chore: )?release[ /]v?\d",
    re.IGNORECASE,
)

# The Conventional Commits types that do-check-pr-title.yml accepts.
COMMIT_TYPES = "build|chore|ci|docs|feat|fix|perf|refactor|revert|style|test"
CONVENTIONAL = re.compile(
    rf"({COMMIT_TYPES})(\([^()]+\))?(?P<breaking>!)?: \S", re.IGNORECASE
)

# The first matching pattern decides the section a commit is listed under.
SECTIONS = (
    ("Features", re.compile(r"feat(\([^()]+\))?!?: ", re.IGNORECASE)),
    ("Bug Fixes", re.compile(r"(fix|fixes|fixed|bug|bugfix)\b", re.IGNORECASE)),
    (
        "Maintenance",
        re.compile(
            r"(build|chore|ci|docs?|perf|refactor|revert|style|tests?)\b", re.IGNORECASE
        ),
    ),
    ("Other Changes", re.compile("")),
)


class ReleaseError(Exception):
    """A problem that stops the release."""


def run(*command, cwd=ROOT):
    """Run a command, showing its output."""
    subprocess.run(command, cwd=cwd, check=True)


def git(*args):
    """Run a git command and return its output."""
    return subprocess.run(
        ("git", *args), cwd=ROOT, check=True, stdout=subprocess.PIPE, encoding="utf-8"
    ).stdout.strip()


def confirm(question):
    """Ask a yes or no question, defaulting to no."""
    try:
        return input(f"{question} [y/N] ").strip().lower() in ("y", "yes")
    except EOFError:
        return False


def parse_version(text):
    """Return an X.Y.Z version without any leading v."""
    version = text.removeprefix("v")
    if not re.fullmatch(r"(0|[1-9]\d*)(\.(0|[1-9]\d*)){2}", version, re.ASCII):
        raise argparse.ArgumentTypeError(f"{text!r} is not an X.Y.Z version")
    return version


def version_key(version):
    """Return a version as a tuple of ints that can be compared."""
    return tuple(int(part) for part in version.split("."))


def version_pattern(name):
    """Return the pattern matching the line that assigns the version."""
    return re.compile(rf'^({name} = ")([^"]*)(")$', re.MULTILINE)


def read_versions(root):
    """Return the version found in each version file."""
    versions = {}
    for path, name in VERSION_FILES.items():
        text = (root / path).read_text(encoding="utf-8")
        found = version_pattern(name).findall(text)
        if len(found) != 1:
            raise ReleaseError(
                f"expected one '{name} = \"...\"' line in {path}, found {len(found)}"
            )
        versions[path] = found[0][1]
    return versions


def check_versions(version, root=ROOT):
    """Raise an error unless every version file holds the version."""
    wrong = [
        f"{path} has {found}"
        for path, found in read_versions(root).items()
        if found != version
    ]
    if wrong:
        raise ReleaseError(f"expected version {version}, but " + ", ".join(wrong))


def write_versions(version):
    """Set the version in every version file."""
    for path, name in VERSION_FILES.items():
        file = ROOT / path
        text = file.read_text(encoding="utf-8")
        text = version_pattern(name).sub(rf"\g<1>{version}\g<3>", text)
        file.write_text(text, encoding="utf-8")


def last_tag(ref):
    """Return the most recent release tag reachable from the ref."""
    return git("describe", "--tags", "--abbrev=0", "--match", "v[0-9]*", ref)


def merged_changes(since, ref):
    """Return the (subject, author) of each change by section, and the noise count."""
    sections = {title: [] for title, _ in SECTIONS}
    skipped = 0
    log = git("log", "--no-merges", "--format=%s%x1f%aN", f"{since}..{ref}")
    for line in log.splitlines():
        subject, author = line.split("\x1f")
        if NOISE.match(subject):
            skipped += 1
            continue
        title = next(title for title, pattern in SECTIONS if pattern.match(subject))
        sections[title].append((subject, author))
    return sections, skipped


def breaking_changes(since, ref):
    """Return the subjects of commits marked as breaking changes."""
    subjects = git("log", "--no-merges", "--format=%s", f"{since}..{ref}").splitlines()
    footers = git(
        "log",
        "--no-merges",
        "--extended-regexp",
        "--grep=^BREAKING[ -]CHANGE: ",
        "--format=%s",
        f"{since}..{ref}",
    ).splitlines()
    return [
        subject
        for subject in subjects
        if subject in footers
        or ((match := CONVENTIONAL.match(subject)) and match["breaking"])
    ]


def suggest_version(previous, sections):
    """Return the next version and the reason, or None if nothing has changed.

    Any feature bumps the minor version.  Anything else bumps the micro version.
    """
    if not any(sections.values()):
        return None
    major, minor, micro = version_key(parse_version(previous))
    features = len(sections["Features"])
    if features:
        return f"{major}.{minor + 1}.0", f"minor bump, feat: {features}"
    fixes = len(sections["Bug Fixes"])
    return f"{major}.{minor}.{micro + 1}", f"micro bump, feat: 0, fix: {fixes}"


def warn_breaking(since, ref):
    """Warn about breaking changes, which never bump the major version."""
    breaking = breaking_changes(since, ref)
    if breaking:
        print("\nWARNING: breaking changes; consider choosing a major version:")
        for subject in breaking:
            print(f"  {subject}")


def changelog_entry(subject, author):
    """Return the changelog line for a change."""
    match = re.fullmatch(r"(.*?)\s*\(#(\d+)\)", subject)
    text, number = match.groups() if match else (subject, None)
    if "`" not in text:
        text = re.sub(r"([\\*_<>\[\]])", r"\\\1", text)
    link = rf" [\#{number}]({REPO_URL}/pull/{number})" if number else ""
    return f"- {text}{link} ({author})"


def changelog_section(version, previous, sections):
    """Return the changelog section for a release."""
    tag = f"v{version}"
    today = datetime.date.today().isoformat()
    blocks = [
        f"## [{tag}]({REPO_URL}/tree/{tag}) ({today})",
        f"[Full Changelog]({REPO_URL}/compare/{previous}...{tag})",
    ]
    for title, changes in sections.items():
        if changes:
            blocks.append(f"**{title}**")
            blocks.append("\n".join(changelog_entry(*change) for change in changes))
    return "\n\n".join(blocks) + "\n"


def release_notes(version):
    """Return the body of the changelog section for a release."""
    text = (ROOT / CHANGELOG).read_text(encoding="utf-8")
    match = re.search(
        rf"^## \[v{re.escape(version)}\].*?\n(.*?)(?=^## |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    if not match or not match[1].strip():
        raise ReleaseError(f"{CHANGELOG} has no section for v{version}")
    return match[1].strip()


def fetch():
    """Fetch the main branch and tags."""
    run("git", "fetch", "--quiet", "--tags", "origin", MAIN_BRANCH)


def status(_args):
    """Show what has been merged since the last release."""
    fetch()
    ref = f"origin/{MAIN_BRANCH}"
    tag = last_tag(ref)
    sections, skipped = merged_changes(tag, ref)
    released = datetime.date.fromisoformat(git("log", "-1", "--format=%cs", tag))
    total = sum(len(changes) for changes in sections.values())
    age = (datetime.date.today() - released).days
    print(f"{total} changes since {tag}, tagged {age} days ago ({released}).")
    for title, changes in sections.items():
        if changes:
            print(f"\n{title} ({len(changes)})")
            for subject, _ in changes:
                print(f"  {subject}")
    print(f"\nNot shown: {skipped} dependency, AUTHORS and release commits.")

    unclear = [
        subject
        for changes in sections.values()
        for subject, _ in changes
        if not CONVENTIONAL.match(subject)
    ]
    if unclear:
        print("\nCheck these for features, as they have no valid type prefix:")
        for subject in unclear:
            print(f"  {subject}")
    warn_breaking(tag, ref)
    suggestion = suggest_version(tag, sections)
    if suggestion:
        print(f"\nSuggested next version: {suggestion[0]} ({suggestion[1]})")
    else:
        print("\nThere is nothing to release.")


def prepare(args):
    """Create, commit and push the release branch."""
    if git("branch", "--show-current") != MAIN_BRANCH:
        raise ReleaseError(f"switch to {MAIN_BRANCH} first")
    if git("status", "--porcelain"):
        raise ReleaseError("the working tree has uncommitted or untracked files")
    fetch()
    if git("rev-parse", "HEAD") != git("rev-parse", f"origin/{MAIN_BRANCH}"):
        raise ReleaseError(f"{MAIN_BRANCH} does not match origin; run git pull first")

    previous = last_tag("HEAD")
    sections, _ = merged_changes(previous, "HEAD")
    version = args.version
    if not version:
        suggestion = suggest_version(previous, sections)
        if not suggestion:
            raise ReleaseError(f"nothing to release since {previous}")
        version, reason = suggestion
        print(f"Using suggested version {version} ({reason}).")
    tag, branch = f"v{version}", f"release/v{version}"

    if git("tag", "--list", tag):
        raise ReleaseError(f"tag {tag} already exists")
    if git("branch", "--list", branch) or git("ls-remote", "--heads", "origin", branch):
        raise ReleaseError(f"branch {branch} already exists")
    if version_key(version) <= version_key(parse_version(previous)):
        raise ReleaseError(f"{version} is not newer than {previous}")
    read_versions(ROOT)

    changelog = (ROOT / CHANGELOG).read_text(encoding="utf-8")
    heading, separator, history = changelog.partition("\n## ")
    if not separator:
        raise ReleaseError(f"{CHANGELOG} has no release sections")

    run("git", "switch", "--quiet", "-c", branch)
    write_versions(version)
    section = changelog_section(version, previous, sections)
    (ROOT / CHANGELOG).write_text(
        f"{heading}\n{section}{separator}{history}", encoding="utf-8"
    )

    files = (*VERSION_FILES, CHANGELOG)
    run("git", "--no-pager", "diff", "--", *files)
    warn_breaking(previous, "HEAD")
    print(f"\nYou can edit {CHANGELOG} now, before answering.")
    if not confirm(f"Commit and push {branch}? (No discards the branch and edits)"):
        run("git", "restore", "--", *files)
        run("git", "switch", "--quiet", MAIN_BRANCH)
        run("git", "branch", "--quiet", "-D", branch)
        print("Cancelled. Nothing was pushed.")
        return

    run("git", "add", "--", *files)
    run("git", "commit", "-m", f"chore: release {tag}")
    run("git", "push", "--set-upstream", "origin", branch)
    print(
        f"\nOpen the pull request: {REPO_URL}/compare/{MAIN_BRANCH}...{branch}?expand=1"
    )
    print(f"Merging it releases {tag} on GitHub and PyPI. Follow the progress at:")
    print(f"{REPO_URL}/actions/workflows/do-release.yml")


def on_pypi(version):
    """Return whether PyPI already has the version."""
    try:
        with urllib.request.urlopen(f"{PYPI_URL}/{version}/json", timeout=30):
            return True
    except urllib.error.HTTPError as error:
        if error.code == HTTPStatus.NOT_FOUND:
            return False
        raise


def publish(args):
    """Build the release from its tag and upload it to PyPI."""
    version, tag = args.version, f"v{args.version}"

    for tool in ("poetry", "twine"):
        if not shutil.which(tool):
            raise ReleaseError(f"{tool} was not found; is the dev environment active?")
    if not git("ls-remote", "--tags", "origin", f"refs/tags/{tag}"):
        raise ReleaseError(
            f"tag {tag} is not on GitHub; has the release pull request been merged "
            "and the release workflow finished?"
        )
    if on_pypi(version):
        raise ReleaseError(f"{version} is already on PyPI")
    run("git", "fetch", "--quiet", "origin", f"refs/tags/{tag}:refs/tags/{tag}")

    with tempfile.TemporaryDirectory(prefix="docformatter-release-") as temp:
        source = Path(temp) / "docformatter"
        run("git", "worktree", "add", "--quiet", "--detach", str(source), tag)
        try:
            check_versions(version, source)
            run("poetry", "build", cwd=source)
            packages = sorted(str(path) for path in (source / "dist").iterdir())
            run("twine", "check", "--strict", *packages)
            print(f"\nBuilt from {tag} ({git('rev-parse', '--short', f'{tag}^{{}}')}):")
            for package in packages:
                print(f"  {Path(package).name}")
            if not confirm("Upload to PyPI? This cannot be undone."):
                print("Cancelled. Nothing was uploaded.")
                return
            run("twine", "upload", *packages)
        finally:
            run("git", "worktree", "remove", "--force", str(source))


def check(args):
    """Check that every version file holds the version."""
    check_versions(args.version)
    print(f"All version files have {args.version}.")


def notes(args):
    """Print the changelog section for the version."""
    print(release_notes(args.version))


def main():
    """Run the requested command."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(required=True, metavar="command")
    for command in (status, prepare, publish, check, notes):
        subparser = commands.add_parser(command.__name__, help=command.__doc__)
        subparser.set_defaults(command=command)
        if command is prepare:
            subparser.add_argument(
                "version",
                nargs="?",
                type=parse_version,
                help="such as 1.7.9 (default: the suggested version)",
            )
        elif command is not status:
            subparser.add_argument("version", type=parse_version, help="such as 1.7.9")
    args = parser.parse_args()
    try:
        args.command(args)
    except (ReleaseError, urllib.error.URLError) as error:
        sys.exit(f"error: {error}")
    except subprocess.CalledProcessError as error:
        sys.exit(f"error: command failed: {' '.join(error.cmd)}")


if __name__ == "__main__":
    main()
