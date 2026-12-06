from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse as Response


class Account:
    def __init__(self, login: str):
        self.storage: IAccountDataSource | None = None
        self.login = login
        self.active_session: int | None = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> int | None:
        return self.active_session

    def init_data_storage(self, accounts_data: IAccountDataSource) -> None:
        self.storage = accounts_data

    @staticmethod
    def _checked_balance(
        response: Response,
        balance_codes: tuple[int, ...],
        *,
        accept_session_error: bool
    ) -> Response:
        if response.code == Response.CONNECTION_ERROR:
            return Response.CONNECTION_ERROR_RESPONSE
        if response.code == Response.NOT_LOGGED:
            return Response.NOT_LOGGED_RESPONSE
        if accept_session_error and response.code == Response.INCORRECT_SESSION:
            return Response.INCORRECT_SESSION_RESPONSE
        if response.code == Response.UNDEFINED_ERROR:
            return response
        if response.code in balance_codes and isinstance(response.body, float):
            return response
        return Response(Response.INCORRECT_RESPONSE, response)

    def withdraw(self, amount: float) -> Response:
        if self.storage is None:
            return Response.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return Response.NOT_LOGGED_RESPONSE
        result = self.storage.withdraw(self.login, self.active_session, amount)
        return self._checked_balance(
            result, (Response.SUCCEED, Response.NO_MONEY), accept_session_error=True
        )

    def deposit(self, amount: float) -> Response:
        if self.storage is None:
            return Response.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return Response.NOT_LOGGED_RESPONSE
        result = self.storage.deposit(self.login, self.active_session, amount)
        return self._checked_balance(
            result, (Response.SUCCEED,), accept_session_error=False
        )

    def get_balance(self) -> Response:
        if self.storage is None:
            return Response.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return Response.NOT_LOGGED_RESPONSE
        result = self.storage.get_balance(self.login, self.active_session)
        return self._checked_balance(
            result, (Response.SUCCEED,), accept_session_error=True
        )
