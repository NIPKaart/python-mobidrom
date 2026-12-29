# Contributing to MOBIDROM

NIPKaart maintains this package independently of its collectors. Keep transport and parsing here.
Municipal selection, moderation and delivery belong in the consuming applications.

## Development

Check [existing issues](https://github.com/NIPKaart/python-mobidrom/issues) before opening a change.
Use a feature branch, link the issue in the pull request and add an appropriate label such as
`enhancement`, `bugfix` or `documentation`. Follow the [code of conduct](CODE_OF_CONDUCT.md).

```sh
uv sync --locked
uv run prek install
uv run ty check examples src tests
uv run prek run --all-files
```

CI installs the wheel in a clean environment on each supported Python version.
Add client tests as `tests/test_*.py` and run them with `uv run pytest`.
Keep tests offline. Document provenance and reuse terms for any data fixtures.
Commit the updated uv.lock with dependency changes. Review template updates manually.

## Verify the wheel

Run from a clean checkout with an empty dist directory.

```sh
uv build --no-sources
check_dir=$(mktemp -d)
uv venv --python 3.13 "$check_dir/venv"
python="$check_dir/venv/bin/python"
uv pip install --python "$python" dist/*.whl
uv pip check --python "$python"
"$python" -I -c "import mobidrom; print(mobidrom.__version__)"
```

## Releases

A maintainer reviews the changes and release notes after CI passes. The source version stays at
`0.0.0`. The release workflow derives the version from a published GitHub release tag such as
`v1.0.0`. A push, pull request or draft release cannot publish the package.

Publishing is disabled by default. Before the first release, verify the PyPI name, configure
PyPI Trusted Publishing for `NIPKaart/python-mobidrom`, workflow `release.yaml`, environment
`release`, and configure the GitHub environment with the intended reviewers. No PyPI token is needed.
Enable the repository variable `PYPI_PUBLISH_ENABLED` with value `true` only when ready.
Publish the reviewed release, verify the workflow and install the exact published version
in a fresh environment before updating downstream pins.
