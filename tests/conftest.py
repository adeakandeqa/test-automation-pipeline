"""Shared fixtures.

Everything environment-specific comes from environment variables, so the
same tests run unchanged on a laptop, in GitHub Actions and in Jenkins.
"""
import os

import pytest
from playwright.sync_api import APIRequestContext, Page, Playwright, expect

from tests.pages.login_page import LoginPage
from tests.pages.todo_page import TodoPage

BASE_URL = os.environ.get("BASE_URL", "http://localhost:5000")
TEST_USER = os.environ.get("TEST_USER", "demo")
TEST_PASSWORD = os.environ.get("TEST_PASSWORD", "demo123")

# CI machines are slower than laptops: give assertions a little more time.
expect.set_options(timeout=int(os.environ.get("EXPECT_TIMEOUT_MS", 7000)))


@pytest.fixture(scope="session")
def base_url() -> str:
    """Overrides pytest-base-url so page.goto('/login') resolves against BASE_URL."""
    return BASE_URL


@pytest.fixture(scope="session")
def credentials() -> dict:
    return {"username": TEST_USER, "password": TEST_PASSWORD}


@pytest.fixture(autouse=True)
def reset_app_state(playwright: Playwright):
    """Give every test a clean, known starting point (no leftover to-dos)."""
    ctx = playwright.request.new_context(base_url=BASE_URL)
    resp = ctx.post("/api/test/reset")
    assert resp.status == 204, (
        f"Could not reset test data ({resp.status}). Is the app running at {BASE_URL} "
        "with ENABLE_TEST_RESET=true?"
    )
    ctx.dispose()
    yield


@pytest.fixture
def api(playwright: Playwright, credentials) -> APIRequestContext:
    """An API client that is already logged in."""
    ctx = playwright.request.new_context(base_url=BASE_URL)
    resp = ctx.post("/api/login", data=credentials)
    assert resp.ok, f"API login failed: {resp.status} {resp.text()}"
    yield ctx
    ctx.dispose()


@pytest.fixture
def anon_api(playwright: Playwright) -> APIRequestContext:
    """An API client that is NOT logged in."""
    ctx = playwright.request.new_context(base_url=BASE_URL)
    yield ctx
    ctx.dispose()


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    return LoginPage(page)


@pytest.fixture
def todo_page(page: Page, login_page: LoginPage, credentials) -> TodoPage:
    """Start the test already logged in, on the to-do page."""
    login_page.open()
    login_page.login(credentials["username"], credentials["password"])
    todos = TodoPage(page)
    todos.should_be_open()
    return todos
