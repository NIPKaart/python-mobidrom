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
The package currently provides an installable Python module. Follow the [async client work][client] for data retrieval.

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

## Example

Check which version you installed:

```python
import mobidrom

print(mobidrom.__version__)
```

## Use cases

[NIPKaart][nipkaart] helps European disability parking card holders plan where to park.
Its [offstreet collector][offstreet] and [municipal collector][municipal] are the first planned users of the package.
Both collectors require Python 3.14 or newer.

## Contributing

See the [contribution and release guide](CONTRIBUTING.md) to get started.
Klaas Schoute created the package. [NIPKaart](mailto:hello@nipkaart.nl) maintains it.

## Setting up development environment

Open the project in a Dev Container or install [uv][uv-install] locally.
The project uses [pypackage-template][template] and tests wheel installation on Python 3.13, 3.14 and 3.15.

[![Open in Dev Containers][devcontainer-shield]][devcontainer]

### Installation

```bash
uv sync --locked
```

### Prek

Install the Git hooks and run all checks:

```bash
uv run prek install
uv run prek run --all-files
```

### Testing

Build the source distribution and wheel:

```bash
uv build --no-sources
```

Follow the [wheel verification steps](CONTRIBUTING.md#verify-the-wheel) to test the package outside the checkout.

## License

Copyright (c) 2026 Klaas Schoute. The [MIT license](LICENSE) covers the code.
Each dataset has its own publisher, license and attribution requirements.

[client]: https://github.com/NIPKaart/python-mobidrom/issues/2
[release]: https://github.com/NIPKaart/python-mobidrom/issues/3
[garages]: https://www.mobilitaetsdaten.nrw/api/ckan/en/dataset/parkplaetze-duesseldorf
[pr]: https://www.mobilitaetsdaten.nrw/api/ckan/en/dataset/parkride-vrr
[accessible]: https://www.mobilitaetsdaten.nrw/api/ckan/en/dataset/behindertenparkplaetze-bielefeld
[nipkaart]: https://nipkaart.nl
[offstreet]: https://github.com/NIPKaart/offstreet-parking
[municipal]: https://github.com/NIPKaart/disabled-parking
[template]: https://github.com/klaasnicolaas/pypackage-template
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
