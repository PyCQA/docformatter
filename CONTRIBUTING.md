# Contributing to docformatter

Thanks for helping to improve docformatter! Bug reports and ideas are welcome on
the [issue tracker](https://github.com/PyCQA/docformatter/issues), and changes are
made through pull requests against the `master` branch.

## Pull request titles

Pull request titles must follow the
[Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)
specification. The titles are used to write the changelog and to choose the next
version number, so a check runs on every pull request.

A title is a type, an optional scope in parentheses, a colon, a space and a short
description:

```text
fix: keep the blank line before nested definitions
feat(cli): add an option to skip module docstrings
```

| Type       | Use it for                                             | Version bump |
|------------|--------------------------------------------------------|--------------|
| `feat`     | A new feature or option                                | Minor        |
| `fix`      | A bug fix                                              | Micro        |
| `docs`     | Documentation only                                     | Micro        |
| `test`     | Adding or correcting tests                             | Micro        |
| `refactor` | A code change that is neither a fix nor a feature      | Micro        |
| `perf`     | A performance improvement                              | Micro        |
| `style`    | Code formatting only                                   | Micro        |
| `build`    | Packaging or dependencies                              | Micro        |
| `ci`       | GitHub workflows and other automation                  | Micro        |
| `chore`    | Other maintenance                                      | Micro        |
| `revert`   | Reverting an earlier change                            | Micro        |

A release gets the largest bump of the changes in it. If your change adds an
option or new behavior, please use `feat`, even if it also resolves an issue.

If your change breaks existing usage, add `!` before the colon, as in
`feat!: remove the --example option`, and explain what breaks in the description.

If the check fails, edit the pull request title and it will run again. You don't
need to close the pull request or rewrite your commits: only the title is checked.

Labels are added to your pull request automatically, using its title and the labels
of any issue it closes. To link an issue, put `Closes #123` in the description.

## Running the checks

The tests and linters run with [tox](https://tox.wiki):

```console
$ python -m pip install tox
$ tox -e py314
$ tox -e pre-commit
```

Replace `py314` with the Python version you have; `tox list` shows the choices.
Please add or update tests when you change how docformatter behaves.

## Files to leave alone

`AUTHORS.rst` is updated automatically. `CHANGELOG.md` and the version number are
updated when a release is made, so please don't change them in your pull request.
