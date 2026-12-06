import os
from pathlib import Path
import shutil
import re

# The fixture starts the Java server distributed with this assignment.
import subprocess  # nosec B404
import time
from uuid import uuid4

import pytest

from ru.hse.client.Client import Client


def _wait_for_server(process, log_path, timeout=30):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline and process.poll() is None:
        output = log_path.read_text(encoding="utf-8", errors="replace")
        port = re.search(r"Listening on http://localhost:(\d+)/", output)
        # The supplied server prints this only after installing the last route.
        if port and "Server is running on http://localhost:" in output:
            return f"http://127.0.0.1:{port.group(1)}"
        time.sleep(0.1)
    output = log_path.read_text(encoding="utf-8", errors="replace")
    raise RuntimeError(f"Java server failed to start.\n{output[-4000:]}")


def _stop(process):
    try:
        process.communicate("stop\n", timeout=5)
    except subprocess.TimeoutExpired:
        process.terminate()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


@pytest.fixture(scope="module")
def server_for_tests(tmp_path_factory):
    external = os.getenv("SERVER_URL")
    if external:
        yield external
        return
    java = shutil.which("java")
    if java is None:
        pytest.fail("Install Java 17 or newer to run the system tests")
    jar = Path(__file__).resolve().parents[4] / "server" / "HomeTask04Java.jar"
    directory = tmp_path_factory.mktemp("java-server")
    log_path = directory / "server.log"
    with log_path.open("w", encoding="utf-8") as log:
        # The executable comes from PATH and the local jar path is fixed.
        process = subprocess.Popen(  # nosec B603
            [java, "-jar", str(jar), "0"],
            cwd=directory,
            stdin=subprocess.PIPE,
            stdout=log,
            stderr=subprocess.STDOUT,
            text=True,
        )
        try:
            yield _wait_for_server(process, log_path)
        finally:
            _stop(process)


@pytest.fixture
def client(server_for_tests):
    return Client(server_for_tests, None)


class TestServerClientSystem:
    def test_client_register_success(self, client, sample_password):
        login = f"register_{uuid4().hex}"
        account = client.register(login, sample_password)
        assert account is not None
        assert type(account.active_session) is int
        assert client.logout(account)

    def test_client_login_success(self, client, sample_password):
        login = f"relogin_{uuid4().hex}"
        account = client.register(login, sample_password)
        assert account is not None
        assert client.logout(account)
        account = client.login(login, sample_password)
        assert account is not None
        assert type(account.active_session) is int
        assert client.logout(account)

    def test_balance_after_deposit_and_withdraw(self, client, sample_password):
        account = client.register(f"balance_{uuid4().hex}", sample_password)
        assert account is not None
        initial = client.get_balance(account)
        assert client.deposit(account, 25.0) == initial + 25.0
        assert client.withdraw(account, 4.5) == initial + 20.5
        assert client.get_balance(account) == initial + 20.5
        assert client.logout(account)
