# MOBIDROM

[![Tests](https://github.com/NIPKaart/python-mobidrom/actions/workflows/tests.yaml/badge.svg)](https://github.com/NIPKaart/python-mobidrom/actions/workflows/tests.yaml)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Python package for [MOBIDROM](https://www.mobilitaetsdaten.nrw/) Parking Light data in North Rhine-Westphalia.
The initial build provides package metadata and a typed import. The [asynchronous client](https://github.com/NIPKaart/python-mobidrom/issues/2) is planned for a later change.

## Install from source

The distribution and import names are both `mobidrom`. Python 3.13 or newer is required.
CI tests Python 3.13, 3.14 and 3.15. Both NIPKaart collectors currently require Python 3.14 or newer.

From a checkout with [uv](https://docs.astral.sh/uv/) installed, run:

```sh
uv sync --locked
uv run python -c "import mobidrom; print(mobidrom.__version__)"
```

The development version is `0.0.0`. The [first PyPI release](https://github.com/NIPKaart/python-mobidrom/issues/3) is pending.

## Contributing

See the [development and release guide](CONTRIBUTING.md). The project uses
[klaasnicolaas/pypackage-template](https://github.com/klaasnicolaas/pypackage-template).

## Licensing

The [MIT license](LICENSE) covers the code. Each data distribution has its own publisher,
reuse terms and attribution requirements. Check those terms before redistributing data or fixtures.
