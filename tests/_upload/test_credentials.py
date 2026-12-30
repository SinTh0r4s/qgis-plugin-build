from __future__ import annotations

import pytest

from qgis_build_backend._upload._credentials import Login, Token, select_credentials


def test_selects_token() -> None:
    assert select_credentials("abc", None, None).unwrap() == Token(token="abc")


def test_selects_login() -> None:
    assert select_credentials(None, "jane", "secret").unwrap() == Login(username="jane", password="secret")


@pytest.mark.parametrize(
    ("token", "username", "password"),
    [
        (None, None, None),
        (None, "jane", None),
        (None, None, "secret"),
        ("abc", "jane", None),
        ("abc", None, "secret"),
        ("abc", "jane", "secret"),
    ],
)
def test_needs_exactly_one_login(token: str | None, username: str | None, password: str | None) -> None:
    error = select_credentials(token, username, password).unwrap_err()

    assert error.message == "Set either --token, or --username and --password"
