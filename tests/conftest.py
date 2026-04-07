# tests/e2e/conftest.py

import os
import socket
import subprocess
import sys
import time
import pytest
from playwright.sync_api import sync_playwright
import requests

@pytest.fixture(scope='session')
def fastapi_server():
    """
    Fixture to start the FastAPI server before E2E tests and stop it after tests complete.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
    except OSError as exc:
        pytest.skip(f"E2E skipped: cannot allocate localhost port in this environment ({exc}).")

    # Start FastAPI app using the same interpreter as the test run.
    fastapi_process = subprocess.Popen(
        [sys.executable, '-m', 'uvicorn', 'main:app', '--host', '127.0.0.1', '--port', str(port)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env={**os.environ},
    )

    # Define the URL to check if the server is up
    server_url = f'http://127.0.0.1:{port}/'
    
    # Wait for the server to start by polling the root endpoint
    timeout = 30  # seconds
    start_time = time.time()
    server_up = False
    
    print("Starting FastAPI server...")
    
    while time.time() - start_time < timeout:
        if fastapi_process.poll() is not None:
            _, stderr_output = fastapi_process.communicate()
            stderr_text = (stderr_output or "").strip()
            lower_stderr = stderr_text.lower()
            if "operation not permitted" in lower_stderr or "permission denied" in lower_stderr:
                pytest.skip(
                    "E2E skipped: environment does not allow binding a local HTTP server."
                )
            raise RuntimeError(
                f"FastAPI server exited before startup (code={fastapi_process.returncode}). "
                f"stderr: {stderr_text}"
            )

        try:
            response = requests.get(server_url, timeout=1)
            if response.status_code == 200:
                server_up = True
                print("FastAPI server is up and running.")
                break
        except requests.exceptions.ConnectionError:
            pass
        time.sleep(1)
    
    if not server_up:
        fastapi_process.terminate()
        _, stderr_output = fastapi_process.communicate()
        raise RuntimeError(
            "FastAPI server failed to start within timeout period. "
            f"stderr: {(stderr_output or '').strip()}"
        )
    
    yield server_url
    
    # Terminate FastAPI server
    print("Shutting down FastAPI server...")
    fastapi_process.terminate()
    fastapi_process.wait()
    print("FastAPI server has been terminated.")

@pytest.fixture(scope="session")
def base_url(fastapi_server):
    """Fixture that provides the running app base URL to E2E tests."""
    return fastapi_server

@pytest.fixture(scope="session")
def playwright_instance_fixture():
    """
    Fixture to manage Playwright's lifecycle.
    """
    with sync_playwright() as p:
        yield p

@pytest.fixture(scope="session")
def browser(playwright_instance_fixture):
    """
    Fixture to launch a browser instance.
    """
    try:
        browser = playwright_instance_fixture.chromium.launch(headless=True)
    except Exception as exc:
        pytest.skip(f"E2E skipped: Playwright Chromium is not available ({exc}).")
    yield browser
    browser.close()

@pytest.fixture(scope="function")
def page(browser):
    """
    Fixture to create a new page for each test.
    """
    page = browser.new_page()
    yield page
    page.close()
