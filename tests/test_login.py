import re

import pytest
from playwright.sync_api import Page, expect

from tests.pages.todo_page import TodoPage


@pytest.mark.smoke
@pytest.mark.ui
def test_valid_user_can_log_in(login_page, credentials, page: Page):
    login_page.open()
    login_page.login(credentials["username"], credentials["password"])

    todos = TodoPage(page)
    todos.should_be_open()
    expect(todos.welcome).to_contain_text(credentials["username"])


@pytest.mark.ui
@pytest.mark.parametrize(
    "username, password",
    [
        ("demo", "wrong-password"),
        ("nobody", "demo123"),
        ("", ""),
    ],
    ids=["wrong-password", "unknown-user", "empty-fields"],
)
def test_invalid_login_is_rejected(login_page, username, password, page: Page):
    login_page.open()
    login_page.login(username, password)

    login_page.should_show_error("Invalid username or password")
    expect(page).to_have_url(re.compile(r"/login$"))


@pytest.mark.ui
def test_protected_page_redirects_to_login(page: Page):
    page.goto("/todos")
    expect(page).to_have_url(re.compile(r"/login$"))


@pytest.mark.ui
def test_user_can_log_out(todo_page: TodoPage, page: Page):
    todo_page.logout()
    expect(page).to_have_url(re.compile(r"/login$"))

    # The session is really gone: going back to /todos sends us to login again.
    page.goto("/todos")
    expect(page).to_have_url(re.compile(r"/login$"))
