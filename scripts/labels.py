#!/usr/bin/env python3
"""Keep the labels on docformatter issues and pull requests up to date.

- ``python scripts/labels.py issue NUMBER`` sets the U: label of an issue from
  its C: and P: labels.
- ``python scripts/labels.py pr NUMBER`` sets the P: label of a pull request from
  its title, and copies the C: and U: labels of the issues that it closes.  Release
  pull requests also get the release label.

These are run by the ``do-prioritize-issues.yml`` and ``do-label-prs.yml``
workflows.  They need the GitHub CLI and the GITHUB_REPOSITORY variable.  Add
``--dry-run`` to show the changes without making them.
"""

# Standard Library Imports
import argparse
import json
import os
import re
import subprocess
import sys
import time
from urllib.parse import quote

# Third Party Imports
from release import CONVENTIONAL

# The P: label for each Conventional Commits type.
TYPE_LABELS = {
    "build": "P: chore",
    "chore": "P: chore",
    "ci": "P: chore",
    "docs": "P: docs",
    "feat": "P: enhancement",
    "fix": "P: bug",
    "perf": "P: enhancement",
    "refactor": "P: refactor",
    "revert": "P: chore",
    "style": "P: chore",
    "test": "P: test",
}

# The U: labels, most urgent first, with the label combinations that lead to each.
URGENCY_RULES = {
    "U: high": [{"C: convention", "P: bug"}],
    "U: medium": [
        {"C: style", "P: bug"},
        {"C: stakeholder", "P: bug"},
        {"C: convention", "P: enhancement"},
    ],
    "U: low": [
        {"C: style", "P: enhancement"},
        {"C: stakeholder", "P: enhancement"},
        {"P: chore"},
        {"P: docs"},
        {"P: test"},
        {"P: refactor"},
    ],
}

RELEASE_TITLE = re.compile(r"chore: release v\d")

CLOSING_KEYWORD = re.compile(
    r"\b(close[sd]?|fix(es|ed)?|resolve[sd]?):?\s+(#|https://|\w+/)", re.IGNORECASE
)

CLOSING_ISSUES_QUERY = """
query($owner: String!, $name: String!, $number: Int!) {
  repository(owner: $owner, name: $name) {
    pullRequest(number: $number) {
      closingIssuesReferences(first: 50) {
        nodes {
          repository { nameWithOwner }
          labels(first: 50) { nodes { name } }
        }
      }
    }
  }
}
"""


def gh_api(*args):
    """Call the GitHub API and return the decoded response."""
    output = subprocess.run(
        ("gh", "api", *args), check=True, stdout=subprocess.PIPE, encoding="utf-8"
    ).stdout
    return json.loads(output) if output.strip() else None


def most_urgent(labels):
    """Return the most urgent U: label present, or None."""
    return next((label for label in URGENCY_RULES if label in labels), None)


def issue_labels(current):
    """Return the labels an issue should have."""
    urgency = next(
        (
            label
            for label, rules in URGENCY_RULES.items()
            if any(rule <= current for rule in rules)
        ),
        None,
    )
    return (current - set(URGENCY_RULES)) | ({urgency} if urgency else set())


def pr_labels(current, title, closed_issues):
    """Return the labels a pull request should have.

    Labels are left alone when there is nothing to base them on: the P: label when
    the title is not valid, and the C: and U: labels when no issue provides them.
    """
    wanted = set(current)
    match = CONVENTIONAL.match(title)
    if match:
        wanted -= set(TYPE_LABELS.values())
        wanted.add(TYPE_LABELS[match[1].lower()])
    if RELEASE_TITLE.match(title):
        wanted.add("release")
    inherited = set().union(*closed_issues)
    wanted |= {label for label in inherited if label.startswith("C: ")}
    urgency = most_urgent(inherited)
    if urgency:
        wanted = (wanted - set(URGENCY_RULES)) | {urgency}
    return wanted


def closing_issue_labels(repo, number):
    """Return the labels of each issue in this repository that the PR closes."""
    owner, name = repo.split("/")
    data = gh_api(
        "graphql",
        "-f",
        f"query={CLOSING_ISSUES_QUERY}",
        "-f",
        f"owner={owner}",
        "-f",
        f"name={name}",
        "-F",
        f"number={number}",
    )
    issues = data["data"]["repository"]["pullRequest"]["closingIssuesReferences"]
    return [
        {label["name"] for label in issue["labels"]["nodes"]}
        for issue in issues["nodes"]
        if issue["repository"]["nameWithOwner"].lower() == repo.lower()
    ]


def update_labels(repo, number, current, wanted, dry_run):
    """Add and remove labels to get from the current to the wanted ones."""
    added, removed = sorted(wanted - current), sorted(current - wanted)
    print(f"#{number}: add {added or 'nothing'}, remove {removed or 'nothing'}")
    if dry_run:
        return
    path = f"repos/{repo}/issues/{number}/labels"
    if added:
        gh_api(path, *(arg for label in added for arg in ("-f", f"labels[]={label}")))
    for label in removed:
        gh_api("--method", "DELETE", f"{path}/{quote(label, safe='')}")


def main():
    """Update the labels of an issue or pull request."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("kind", choices=("issue", "pr"))
    parser.add_argument("number", type=int)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    repo = os.environ["GITHUB_REPOSITORY"]

    try:
        # Pull requests are issues too, so this works for both.
        item = gh_api(f"repos/{repo}/issues/{args.number}")
        current = {label["name"] for label in item["labels"]}
        if args.kind == "issue":
            wanted = issue_labels(current)
        else:
            closed_issues = closing_issue_labels(repo, args.number)
            # GitHub may need a moment to link the issues of a new pull request.
            for _ in range(3):
                if closed_issues or not CLOSING_KEYWORD.search(item["body"] or ""):
                    break
                time.sleep(5)
                closed_issues = closing_issue_labels(repo, args.number)
            wanted = pr_labels(current, item["title"], closed_issues)
        update_labels(repo, args.number, current, wanted, args.dry_run)
    except subprocess.CalledProcessError as error:
        sys.exit(f"error: GitHub API call failed with exit code {error.returncode}")


if __name__ == "__main__":
    main()
