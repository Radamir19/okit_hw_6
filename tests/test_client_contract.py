from unittest.mock import Mock, create_autospec, patch

import pytest
import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse as Response
from ru.hse.client.AccountManager import AccountManager
from ru.hse.client.ApiClient import ApiClient


@pytest.mark.parametrize("operation", ["register", "login"])
def test_zero_is_a_valid_session(operation, sample_password):
    auth = create_autospec(IAuthorizationSource, instance=True)
    data = create_autospec(IAccountDataSource, instance=True)
    getattr(auth, operation).return_value = Response(0, 0)
    auth.logout.return_value = Response(0)
    manager = AccountManager(auth, data)
    account = getattr(manager, operation)("user", sample_password)
    assert account.active_session == 0
    assert manager.logout(account)
    auth.logout.assert_called_once_with("user", 0)


@pytest.mark.parametrize("keyword", ["balance", "amount"])
def test_deposit_accepts_both_public_keywords(keyword):
    client = ApiClient("https://example.test/")
    with patch("requests.post", return_value=Mock(text="0")) as post:
        assert client.deposit("u", 4, **{keyword: 7.5}).code == Response.SUCCEED
    post.assert_called_once_with(
        "https://example.test/account/deposit",
        json={"login": "u", "session": 4, "amount": 7.5},
        timeout=(3.05, 10),
    )


def test_http_timeout_is_a_connection_error():
    with patch("requests.post", side_effect=requests.Timeout):
        result = ApiClient("https://example.test").get_balance("u", 1)
    assert result.code == Response.CONNECTION_ERROR


def test_ping_uses_the_requested_number_of_probes():
    api = ApiClient("http://127.0.0.1")
    with patch(
        "ru.hse.client.ApiClient.icmp_ping", return_value=Mock(is_alive=True)
    ) as echo:
        assert api.ping("127.0.0.1", 2)
    echo.assert_called_once_with("127.0.0.1", count=2, timeout=1, privileged=False)
