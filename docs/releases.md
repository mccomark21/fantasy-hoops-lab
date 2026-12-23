# Releases

The project uses [Semantic Versioning](https://semver.org/). [release-please](https://github.com/googleapis/release-please) makes the releases from the Conventional Commits on `main`. The first version is `0.1.0`, from `pyproject.toml`.

1. Give each PR a Conventional Commits title, for example `fix(adds): keep the saved plan`. The `pr-title` check fails on other titles. A squash merge uses the PR title as the commit message when the repo default for squash commits is the PR title.
2. After each push to `main`, the `release-please` workflow opens or updates one release PR, `chore(main): release X.Y.Z`. The PR changes the version in `pyproject.toml` and `.release-please-manifest.json`, and adds the new entries to `CHANGELOG.md`.
3. Review and merge the release PR like any other PR. CI does not start by itself on this PR, because the workflow opens it with `GITHUB_TOKEN`. To start CI, close the PR and open it again.
4. When the release PR merges, release-please makes the tag `vX.Y.Z` and the GitHub release.

A `feat` commit raises the minor version. A `fix` commit raises the patch version. A `!` after the type, or a `BREAKING CHANGE:` footer, raises the minor version while the version is below `1.0.0`, and the major version after that. To release `1.0.0`, add a `Release-As: 1.0.0` footer to a commit on `main`. `docs`, `test`, `ci` and `chore` commits alone do not start a release. Do not change the version by hand. The settings are in [`release-please-config.json`](../release-please-config.json).
