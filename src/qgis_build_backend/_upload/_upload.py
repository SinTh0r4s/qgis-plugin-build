# pragma: exclude file - only a real upload shows whether plugins.qgis.org accepts it

from __future__ import annotations

from base64 import b64encode
from http import HTTPStatus
from typing import TYPE_CHECKING
from xmlrpc.client import Binary, Fault, ProtocolError, ServerProxy
from zipfile import ZipFile, is_zipfile

import httpx
from typani import Err, Ok, Result

from qgis_build_backend._upload._credentials import Login, Token
from qgis_build_backend._upload._error import UploadError

if TYPE_CHECKING:
    from pathlib import Path


def upload(plugin_zip: Path, credentials: Token | Login, repository: str) -> Result[None, UploadError]:
    if not is_zipfile(plugin_zip):
        return Err(UploadError(message=f"Not a zip file: {plugin_zip}"))
    if isinstance(credentials, Token):
        return _upload_with_token(plugin_zip, credentials, repository)
    return _upload_with_login(plugin_zip, credentials, repository)


def _upload_with_token(plugin_zip: Path, credentials: Token, repository: str) -> Result[None, UploadError]:
    with ZipFile(plugin_zip) as archive:
        package_name = archive.namelist()[0].partition("/")[0]
    try:
        response = httpx.post(
            f"{repository}/plugins/api/{package_name}/version/add/",
            headers={"Authorization": f"Bearer {credentials.token}"},
            files={"package": (plugin_zip.name, plugin_zip.read_bytes(), "application/zip")},
            timeout=60,
        )
    except httpx.HTTPError as error:
        return Err(UploadError(message=f"Upload failed: {error}"))
    if response.status_code == HTTPStatus.FORBIDDEN:
        return Err(
            UploadError(
                message=f"The token was rejected for {package_name!r}: {response.text}\n"
                "A token only works for the plugin it was created for. "
                "Upload the first version of a new plugin with username and password."
            )
        )
    if not response.is_success:
        return Err(UploadError(message=f"Upload failed ({response.status_code}): {response.text}"))
    return Ok(None)


def _upload_with_login(plugin_zip: Path, credentials: Login, repository: str) -> Result[None, UploadError]:
    login = b64encode(f"{credentials.username}:{credentials.password}".encode()).decode()
    try:
        with ServerProxy(f"{repository}/plugins/RPC2/", headers=[("Authorization", f"Basic {login}")]) as server:
            server.plugin.upload(Binary(plugin_zip.read_bytes()))
    except Fault as error:
        return Err(UploadError(message=f"Upload failed: {error.faultString}"))
    except ProtocolError as error:
        return Err(UploadError(message=f"Upload failed ({error.errcode}): {error.errmsg}"))
    except OSError as error:
        return Err(UploadError(message=f"Upload failed: {error}"))
    return Ok(None)
