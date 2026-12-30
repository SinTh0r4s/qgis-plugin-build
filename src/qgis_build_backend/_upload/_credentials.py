from __future__ import annotations

from pydantic import BaseModel
from typani import Err, Ok, Result

from qgis_build_backend._upload._error import UploadError


class Token(BaseModel):
    token: str


class Login(BaseModel):
    username: str
    password: str


def select_credentials(
    token: str | None, username: str | None, password: str | None
) -> Result[Token | Login, UploadError]:
    match token, username, password:
        case str(), None, None:
            return Ok(Token(token=token))
        case None, str(), str():
            return Ok(Login(username=username, password=password))
        case _:
            return Err(UploadError(message="Set either --token, or --username and --password"))
