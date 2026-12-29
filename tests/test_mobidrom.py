"""Check the installed distribution and its public import."""

from importlib.metadata import distribution
from importlib.resources import files

import mobidrom


def test_distribution() -> None:
    """The distribution and import share a name and a release version."""
    package = distribution("mobidrom")
    assert package.name == mobidrom.__name__
    assert mobidrom.__version__ == package.version
    assert package.metadata["License-Expression"] == "MIT"


def test_typing_marker() -> None:
    """Type checkers should find the PEP 561 marker."""
    assert files(mobidrom).joinpath("py.typed").is_file()
