from collections import deque
from threading import Lock

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse as Response


class AccountManager:
    def __init__(
        self,
        serv: IAuthorizationSource | None,
        server_accounts_data: IAccountDataSource | None,
    ):
        self.exceptions_list: deque[OperationException] = deque()
        self.accounts_lock = Lock()
        self.exceptions_lock = Lock()
        self.active_accounts: dict[str, Account] = {}
        self.init(serv, server_accounts_data)

    @staticmethod
    def get_encoded_password(password: str | None = None) -> str | None:
        return f"encoded_{password}" if password else None

    def init(
        self,
        auth_source: IAuthorizationSource | None,
        data_source: IAccountDataSource | None,
    ) -> None:
        if hasattr(self, "server_auth_data"):
            raise OperationException(Response.ALREADY_INITIATED_RESPONSE)
        if auth_source is None or data_source is None:
            raise OperationException(Response.NULL_ARGUMENT_EXCEPTION)
        self.server_auth_data = auth_source
        self.server_accounts_data = data_source

    def register(self, login: str | None, password: str | None) -> Account | None:
        return self._authenticate(login, password, registering=True)

    def login(self, login: str | None, password: str | None) -> Account | None:
        return self._authenticate(login, password, registering=False)

    def _authenticate(
        self, login: str | None, password: str | None, *, registering: bool
    ) -> Account | None:
        encoded = self.get_encoded_password(password)
        if not login or encoded is None:
            self.register_exception(
                OperationException(Response.NULL_ARGUMENT_EXCEPTION)
            )
            return None
        with self.accounts_lock:
            existing = self.active_accounts.get(login)
            if existing is not None:
                error = (
                    Response.ALREADY_INITIATED_RESPONSE
                    if registering
                    else Response(Response.ALREADY_LOGGED, existing.active_session)
                )
                self.register_exception(OperationException(error))
                return None
            authenticate = self.call_register if registering else self.call_login
            response = authenticate(login, encoded)
            return self._record_authentication(login, response)

    def _record_authentication(self, login: str, response: Response) -> Account | None:
        if response.code == Response.SUCCEED and isinstance(response.body, Account):
            self.active_accounts[login] = response.body
            return response.body
        if response.code == Response.ALREADY_INITIATED:
            response = Response(Response.INCORRECT_RESPONSE, response)
        self.register_exception(OperationException(response))
        return None

    def call_register(self, login: str, password: str) -> Response:
        result = self.server_auth_data.register(login, password)
        return self._session_response(
            login,
            result,
            (
                Response.CONNECTION_ERROR,
                Response.UNDEFINED_ERROR,
                Response.ALREADY_INITIATED,
            ),
        )

    def call_login(self, login: str, password: str) -> Response:
        result = self.server_auth_data.login(login, password)
        return self._session_response(
            login,
            result,
            (
                Response.CONNECTION_ERROR,
                Response.UNDEFINED_ERROR,
                Response.NO_USER_INCORRECT_PASSWORD,
                Response.ALREADY_LOGGED,
            ),
        )

    def _session_response(
        self, login: str, response: Response, known_errors: tuple[int, ...]
    ) -> Response:
        if response.code in known_errors:
            return response
        session = response.body
        if (
            response.code == Response.SUCCEED
            and isinstance(session, int)
            and not isinstance(session, bool)
        ):
            account = Account(login)
            account.active_session = session
            account.init_data_storage(self.server_accounts_data)
            return Response(Response.SUCCEED, account)
        return Response(Response.INCORRECT_RESPONSE, response)

    def call_logout(self, account: Account) -> Response:
        session = account.get_active_session()
        if session is None:
            return Response.NOT_LOGGED_RESPONSE
        response = self.server_auth_data.logout(account.get_login(), session)
        if response.code in (
            Response.SUCCEED,
            Response.CONNECTION_ERROR,
            Response.UNDEFINED_ERROR,
            Response.NOT_LOGGED,
            Response.INCORRECT_SESSION,
        ):
            return response
        return Response(Response.INCORRECT_RESPONSE, response)

    def logout(self, account: Account | None) -> bool:
        if account is None or not account.get_login():
            self.register_exception(
                OperationException(Response.NULL_ARGUMENT_EXCEPTION)
            )
            return False
        login = account.get_login()
        with self.accounts_lock:
            active = self.active_accounts.get(login)
            if active is None:
                self.register_exception(
                    OperationException(Response.NOT_LOGGED_RESPONSE)
                )
                return False
            response = self.call_logout(active)
            if response.code == Response.SUCCEED:
                del self.active_accounts[login]
                return True
            self.register_exception(OperationException(response))
            return False

    def register_exception(self, exception: OperationException) -> None:
        with self.exceptions_lock:
            self.exceptions_list.append(exception)

    def get_exceptions(self) -> list[OperationException]:
        with self.exceptions_lock:
            return list(self.exceptions_list)
