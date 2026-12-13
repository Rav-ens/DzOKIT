import os
import re
import shutil
import subprocess  # nosec B404
from pathlib import Path

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str):
        self.connection_uri = url

    def withdraw(self, login: str, session: int, balance: float) -> OperationResponse:
        return self._post(
            "/account/withdraw", {"login": login, "session": session, "amount": balance}
        )

    def deposit(self, login: str, session: int, balance: float) -> OperationResponse:
        return self._post(
            "/account/deposit", {"login": login, "session": session, "amount": balance}
        )

    def get_balance(self, login: str, session: int) -> OperationResponse:
        return self._post("/account/balance", {"login": login, "session": session})

    def register(self, login: str, password: str) -> OperationResponse:
        return self._post("/register", {"login": login, "password": password})

    def login(self, login: str, password: str) -> OperationResponse:
        return self._post("/login", {"login": login, "password": password})

    def logout(self, login: str, active_session: int) -> OperationResponse:
        return self._post(
            "/account/logout", {"login": login, "session": active_session}
        )

    def _post(
        self, endpoint: str, body: dict[str, str | int | float]
    ) -> OperationResponse:
        try:
            response = requests.post(
                f"{self.connection_uri}{endpoint}", json=body, timeout=5
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except (requests.ConnectionError, requests.Timeout) as error:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(error))
        except requests.RequestException as error:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(error))

    def ping(self, host: str, retry_count: int) -> bool:
        if not re.fullmatch(r"[A-Za-z0-9:][A-Za-z0-9.:%_-]*", host):
            return False
        if os.name == "nt":
            system_root = Path(os.environ.get("SystemRoot", r"C:\Windows"))
            executable = str(system_root / "System32" / "PING.EXE")
            count_flag = "-n"
        else:
            executable = shutil.which("ping", path=os.defpath)
            count_flag = "-c"
        if executable is None:
            return False
        for _ in range(max(1, retry_count)):
            if self._ping_once(executable, count_flag, host):
                return True
        return False

    @staticmethod
    def _ping_once(executable: str, count_flag: str, host: str) -> bool:
        try:
            result = subprocess.run(  # nosec B603
                [executable, count_flag, "1", host],
                timeout=2,
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except (OSError, subprocess.TimeoutExpired):
            return False
        return result.returncode == 0
