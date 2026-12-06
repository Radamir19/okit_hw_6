import requests
from icmplib import ICMPLibError, ping as icmp_ping

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse as Response


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str):
        self.connection_uri = url.rstrip("/")

    def _post(self, path: str, payload: dict[str, object]) -> Response:
        try:
            response = requests.post(
                f"{self.connection_uri}{path}", json=payload, timeout=(3.05, 10)
            )
            response.raise_for_status()
        except (requests.ConnectionError, requests.Timeout) as exc:
            return Response(Response.CONNECTION_ERROR, str(exc))
        except requests.RequestException as exc:
            return Response(Response.UNDEFINED_ERROR, str(exc))
        return Response.from_string(response.text)

    def withdraw(self, login: str, session: int, balance: float) -> Response:
        return self._post(
            "/account/withdraw", {"login": login, "session": session, "amount": balance}
        )

    def deposit(
        self,
        login: str,
        session: int,
        balance: float | None = None,
        *,
        amount: float | None = None,
    ) -> Response:
        # The interface uses "balance", while existing clients also pass "amount".
        if (balance is None) == (amount is None):
            raise TypeError("Pass exactly one deposit amount")
        value = balance if amount is None else amount
        return self._post(
            "/account/deposit", {"login": login, "session": session, "amount": value}
        )

    def get_balance(self, login: str, session: int) -> Response:
        return self._post("/account/balance", {"login": login, "session": session})

    def register(self, login: str, password: str) -> Response:
        return self._post("/register", {"login": login, "password": password})

    def login(self, login: str, password: str) -> Response:
        return self._post("/login", {"login": login, "password": password})

    def logout(self, login: str, active_session: int) -> Response:
        return self._post(
            "/account/logout", {"login": login, "session": active_session}
        )

    def ping(self, host: str, retry_count: int) -> bool:
        try:
            reply = icmp_ping(
                host, count=max(1, retry_count), timeout=1, privileged=False
            )
        except (ICMPLibError, OSError):
            return False
        return reply.is_alive
