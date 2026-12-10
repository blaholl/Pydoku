"""Pydoku entrypoint."""

from .utils.cli import cli

if __name__ == "__main__":
    try:
        cli(obj={}, standalone_mode=False)
    except SystemExit as err:
        if err.code:
            raise
