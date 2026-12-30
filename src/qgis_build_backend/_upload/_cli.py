# pragma: exclude file - only connects the command line with the upload

from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated, Final

import typer
from typani import Err

from qgis_build_backend._upload._credentials import select_credentials
from qgis_build_backend._upload._upload import upload

app = typer.Typer(no_args_is_help=True)

_LOGIN_PANEL: Final[str] = "Login with username and password"


@app.command()
def publish_command(
    plugin_zip: Annotated[Path, typer.Argument(exists=True, dir_okay=False)],
    token: Annotated[str | None, typer.Option(envvar="QGIS_PLUGIN_TOKEN", rich_help_panel="Login with token")] = None,
    username: Annotated[str | None, typer.Option(envvar="QGIS_PLUGIN_USERNAME", rich_help_panel=_LOGIN_PANEL)] = None,
    password: Annotated[str | None, typer.Option(envvar="QGIS_PLUGIN_PASSWORD", rich_help_panel=_LOGIN_PANEL)] = None,
    repository: Annotated[str, typer.Option(help="Address of the plugin repository")] = "https://plugins.qgis.org",
) -> None:
    """Upload a plugin zip with either a token or a username and password."""
    credentials = select_credentials(token, username, password)
    if isinstance(credentials, Err):
        raise typer.BadParameter(credentials.err.message)

    result = upload(plugin_zip, credentials.unwrap(), repository.rstrip("/"))
    if isinstance(result, Err):
        sys.exit(result.err.message)
    typer.echo(f"Uploaded {plugin_zip.name}. QGIS checks and approves it before it is published.")
