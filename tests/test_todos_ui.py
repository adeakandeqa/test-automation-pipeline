import pytest
from playwright.sync_api import expect

from tests.pages.todo_page import TodoPage


@pytest.mark.smoke
@pytest.mark.ui
def test_add_a_todo(todo_page: TodoPage):
    expect(todo_page.empty_state).to_be_visible()

    todo_page.add("Write CI pipeline")

    expect(todo_page.titles).to_have_text(["Write CI pipeline"])


@pytest.mark.ui
def test_todos_keep_their_order(todo_page: TodoPage):
    for title in ["First", "Second", "Third"]:
        todo_page.add(title)

    expect(todo_page.titles).to_have_text(["First", "Second", "Third"])


@pytest.mark.ui
def test_blank_todo_is_ignored(todo_page: TodoPage):
    todo_page.add("   ")

    expect(todo_page.items).to_have_count(0)
    expect(todo_page.empty_state).to_be_visible()


@pytest.mark.ui
def test_complete_and_undo_a_todo(todo_page: TodoPage):
    todo_page.add("Buy milk")
    title = todo_page.item("Buy milk").get_by_test_id("todo-title")

    todo_page.toggle("Buy milk")
    expect(title).to_have_class("done")

    todo_page.toggle("Buy milk")
    expect(title).not_to_have_class("done")


@pytest.mark.ui
def test_delete_a_todo(todo_page: TodoPage):
    todo_page.add("Keep me")
    todo_page.add("Delete me")

    todo_page.delete("Delete me")

    expect(todo_page.titles).to_have_text(["Keep me"])


@pytest.mark.ui
def test_todo_created_via_api_shows_in_ui(api, todo_page: TodoPage):
    """Mixing layers: set up data quickly through the API, check it in the UI."""
    api.post("/api/todos", data={"title": "Created by API"})

    todo_page.page.reload()

    expect(todo_page.titles).to_have_text(["Created by API"])
