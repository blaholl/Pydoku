import click

from ..__version__ import __version__
from ..commands import add, check, run_all, solve

CONTEXT_SETTINGS = {"help_option_names": ["-h", "--help"]}


@click.group(name="Pydoku", context_settings=CONTEXT_SETTINGS, no_args_is_help=True)
@click.version_option(__version__)
def cli() -> None:
    """Pydoku is complex, automated Sudoku puzzle solver that uses programmatic
    implementations of known Sudoku techniques rather than brute force.

    \b
     _____  __   __ ______   _____  _     _ _     _
    |_____]   \_/   |     \ |     | |____/  |     |
    |          |    |_____/ |_____| |    \_ |_____|
    """  # noqa: W605


cli.add_command(solve)
cli.add_command(add)
cli.add_command(run_all)
cli.add_command(check)
