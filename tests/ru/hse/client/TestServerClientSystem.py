import os
import re
import time
from contextlib import suppress
from pathlib import Path
from subprocess import PIPE, STDOUT, Popen, TimeoutExpired, run  # nosec B404
from tempfile import TemporaryDirectory, TemporaryFile
from uuid import uuid4

import pytest
import requests

from ru.hse.client.Client import Client


def _find_java() -> Path:
    name = "java.exe" if os.name == "nt" else "java"
    directories = [Path(path) for path in os.get_exec_path() if path]
    if java_home := os.getenv("JAVA_HOME"):
        directories.insert(0, Path(java_home) / "bin")
    for directory in directories:
        java = directory / name
        if not java.is_absolute() or not java.is_file():
            continue
        with suppress(OSError, TimeoutExpired):
            result = run(  # nosec B603
                [java, "-version"], stdout=PIPE, stderr=STDOUT, text=True, timeout=5
            )
            version = re.search(r'version "(\d+)', result.stdout)
            if result.returncode == 0 and version and int(version[1]) >= 17:
                return java
    pytest.fail("Set JAVA_HOME to a JDK 17+ installation for the system tests")


def _wait_for_server(process: Popen, timeout: float = 15) -> None:
    deadline = time.monotonic() + timeout
    while process.poll() is None and time.monotonic() < deadline:
        # Javalin accepts connections before the server registers its routes.
        with suppress(requests.RequestException):
            response = requests.post(
                "http://127.0.0.1:7000/account/balance",
                json={"login": "readiness_probe", "session": 0},
                timeout=0.3,
            )
            if response.status_code == 200:
                return
        time.sleep(0.1)
    raise RuntimeError("The Java test server did not start on 127.0.0.1:7000")


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self):
        if os.getenv("SERVER_URL"):
            yield
            return

        jar = Path(__file__).resolve().parents[4] / "server" / "HomeTask04Java.jar"
        java = _find_java()

        with TemporaryDirectory() as run_dir, TemporaryFile() as log:
            with Popen(  # nosec B603
                [java, "-jar", str(jar)],
                cwd=run_dir,
                stdin=PIPE,
                stdout=log,
                stderr=STDOUT,
                text=True,
            ) as process:
                try:
                    _wait_for_server(process)
                    yield
                except RuntimeError as error:
                    log.seek(0)
                    pytest.fail(
                        f"{error}. Use JDK 17+ (JAVA_HOME).\n"
                        f"{log.read().decode(errors='replace')}"
                    )
                finally:
                    if process.poll() is None:
                        try:
                            process.communicate("stop\n", timeout=5)
                        except TimeoutExpired:
                            process.kill()
                            process.communicate()

    def setup_method(self):
        self.client = Client(os.getenv("SERVER_URL", "http://127.0.0.1:7000"), None)

    def test_client_register_success(self):
        account = self.client.register(f"register_{uuid4().hex}", "somePassword")
        assert account is not None
        try:
            assert account.active_session is not None
        finally:
            self.client.logout(account)

    def test_client_login_success(self):
        login = f"relogin_{uuid4().hex}"
        account = self.client.register(login, "somePassword")
        assert account is not None
        self.client.logout(account)

        account = self.client.login(login, "somePassword")
        assert account is not None
        try:
            assert account.active_session is not None
        finally:
            self.client.logout(account)

    def test_client_balance_operations(self):
        account = self.client.register(f"balance_{uuid4().hex}", "somePassword")
        assert account is not None
        try:
            assert self.client.get_balance(account) == pytest.approx(0.0)
            assert self.client.deposit(account, 10.0) == pytest.approx(10.0)
            assert self.client.withdraw(account, 3.0) == pytest.approx(7.0)
            assert self.client.get_balance(account) == pytest.approx(7.0)
        finally:
            self.client.logout(account)
