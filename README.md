# MOBIDROM

<!-- PROJECT SHIELDS -->
![Python Versions][python-versions-shield]
![Project Stage][project-stage-shield]
![Project Maintenance][maintenance-shield]
[![License][license-shield]](LICENSE)

[![GitHub Activity][commits-shield]][commits-url]
[![GitHub Last Commit][last-commit-shield]][commits-url]
[![Open in Dev Containers][devcontainer-shield]][devcontainer]

[![Build Status][build-shield]][build-url]
[![Typing Status][typing-shield]][typing-url]

An unofficial Python package for MOBIDROM Parking Light data in North Rhine-Westphalia, Germany.

## About

MOBIDROM publishes parking information from municipalities, transport networks and parking operators.
The package includes the asynchronous HTTP client. Public methods for retrieving Parking Light datasets are [in development][client].

## Installation

The distribution and import name is `mobidrom`. Until the [first PyPI release][release], install from a checkout with Python 3.13 or newer:

```bash
python -m pip install .
```

## Datasets

The first client will target three kinds of Parking Light feeds:

- [Parking facilities in Düsseldorf][garages] with general occupancy where available
- [Park and Ride locations in the Rhine-Ruhr region][pr]
- [Accessible parking locations in Bielefeld][accessible]

One location can represent multiple spaces. A garage's general free-space count cannot tell you whether an accessible bay is available.

### Example

Open and close a client without requesting data:

```python
import asyncio

from mobidrom import MOBIDROM


async def main() -> None:
    """Open a client with a ten-second request timeout."""
    async with MOBIDROM(request_timeout=10) as client:
        print(client.request_timeout)


if __name__ == "__main__":
    asyncio.run(main())
```

## Use cases

[NIPKaart][nipkaart] helps European disability parking card holders plan where to park.
Its [offstreet collector][offstreet] and [municipal collector][municipal] are the first planned users of the package.
Both collectors require Python 3.14 or newer.

## Contributing

This is an active open-source project. We are always open to people who want to
use the code or contribute to it.

We've set up a separate document for our
[contribution guidelines](CONTRIBUTING.md).

Thank you for being involved! :heart_eyes:

## Setting up development environment

The simplest way to begin is by utilizing the [Dev Container][devcontainer]
feature of Visual Studio Code or by opening a CodeSpace directly on GitHub.
By clicking the button below you immediately start a Dev Container in Visual Studio Code.

[![Open in Dev Containers][devcontainer-shield]][devcontainer]

This Python project relies on [uv][uv] as its dependency manager,
providing comprehensive management and control over project dependencies.

You need at least:

- Python 3.13+
- [uv][uv-install]

### Installation

Install all packages, including all development requirements:

```bash
uv sync --locked
```

_uv creates a project virtual environment in `.venv` and installs the locked dependencies._

### Prek

This repository uses the [prek][prek] framework, all changes
are linted and tested with each commit. To setup the prek check, run:

```bash
uv run prek install
```

And to run all checks and tests manually, use the following command:

```bash
uv run prek run --all-files
```

### Testing

It uses [pytest](https://docs.pytest.org/en/stable/) as the test framework. To run the tests:

```bash
uv run pytest
```

### Releases

NIPKaart maintains this package. The [first release][release] requires PyPI Trusted Publishing
for `NIPKaart/python-mobidrom`, workflow `release.yaml`, and the GitHub environment `release`.
After CI passes, a maintainer can publish a reviewed GitHub release. The workflow derives
the package version from the tag and publishes to PyPI. Merging a pull request only updates
the release draft.

## License

Copyright (c) 2026 Klaas Schoute. Contact [NIPKaart](mailto:hello@nipkaart.nl) for maintenance. The [MIT license](LICENSE) covers the code.
Each dataset has its own publisher, license and attribution requirements.

[client]: https://github.com/NIPKaart/python-mobidrom/issues/2
[release]: https://github.com/NIPKaart/python-mobidrom/issues/3
[garages]: https://www.mobilitaetsdaten.nrw/api/ckan/en/dataset/parkplaetze-duesseldorf
[pr]: https://www.mobilitaetsdaten.nrw/api/ckan/en/dataset/parkride-vrr
[accessible]: https://www.mobilitaetsdaten.nrw/api/ckan/en/dataset/behindertenparkplaetze-bielefeld
[nipkaart]: https://nipkaart.nl
[offstreet]: https://github.com/NIPKaart/offstreet-parking
[municipal]: https://github.com/NIPKaart/disabled-parking
[uv-install]: https://docs.astral.sh/uv/getting-started/installation/

<!-- MARKDOWN LINKS & IMAGES -->
[python-versions-shield]: https://img.shields.io/badge/python-3.13%20%7C%203.14%20%7C%203.15-blue
[project-stage-shield]: https://img.shields.io/badge/project%20stage-in%20development-orange
[license-shield]: https://img.shields.io/badge/license-MIT-blue.svg
[build-shield]: https://github.com/NIPKaart/python-mobidrom/actions/workflows/tests.yaml/badge.svg
[build-url]: https://github.com/NIPKaart/python-mobidrom/actions/workflows/tests.yaml
[commits-shield]: https://img.shields.io/github/commit-activity/y/NIPKaart/python-mobidrom.svg
[commits-url]: https://github.com/NIPKaart/python-mobidrom/commits/main
[devcontainer-shield]: https://img.shields.io/static/v1?label=Dev%20Containers&message=Open&color=blue&logo=visualstudiocode
[devcontainer]: https://vscode.dev/redirect?url=vscode://ms-vscode-remote.remote-containers/cloneInVolume?url=https://github.com/NIPKaart/python-mobidrom
[last-commit-shield]: https://img.shields.io/github/last-commit/NIPKaart/python-mobidrom.svg
[maintenance-shield]: https://img.shields.io/maintenance/yes/2026.svg
[typing-shield]: https://github.com/NIPKaart/python-mobidrom/actions/workflows/typing.yaml/badge.svg
[typing-url]: https://github.com/NIPKaart/python-mobidrom/actions/workflows/typing.yaml
[uv]: https://docs.astral.sh/uv/
[prek]: https://github.com/j178/prek
