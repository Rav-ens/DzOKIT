from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class Account:
    def __init__(self, login: str):
        self.login = login
        self.active_session: int | None = None
        self.storage: IAccountDataSource | None = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> int | None:
        return self.active_session

    def withdraw(self, amount: float) -> OperationResponse:
        session = self.active_session
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.withdraw(self.login, session, amount)
        if response.code == OperationResponse.INCORRECT_SESSION:
            return OperationResponse.INCORRECT_SESSION_RESPONSE
        if response.code == OperationResponse.NO_MONEY:
            if isinstance(response.body, float):
                return OperationResponse(OperationResponse.NO_MONEY, response.body)
        return self._balance_response(response)

    def deposit(self, amount: float) -> OperationResponse:
        session = self.active_session
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        return self._balance_response(self.storage.deposit(self.login, session, amount))

    def get_balance(self) -> OperationResponse:
        session = self.active_session
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.get_balance(self.login, session)
        if response.code == OperationResponse.INCORRECT_SESSION:
            return OperationResponse.INCORRECT_SESSION_RESPONSE
        return self._balance_response(response)

    @staticmethod
    def _balance_response(response: OperationResponse) -> OperationResponse:
        if response.code == OperationResponse.CONNECTION_ERROR:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if response.code == OperationResponse.NOT_LOGGED:
            return OperationResponse.NOT_LOGGED_RESPONSE
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        if response.code == OperationResponse.SUCCEED and isinstance(
            response.body, float
        ):
            return OperationResponse(OperationResponse.SUCCEED, response.body)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def init_data_storage(self, accounts_data: IAccountDataSource) -> None:
        self.storage = accounts_data
