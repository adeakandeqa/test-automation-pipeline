import re

from playwright.sync_api import Page, expect


class TodoPage:
    def __init__(self, page: Page):
        self.page = page
        self.welcome = page.get_by_test_id("welcome")
        self.new_todo = page.get_by_test_id("new-todo")
        self.add_button = page.get_by_test_id("add-todo")
        self.items = page.get_by_test_id("todo-item")
        self.titles = page.get_by_test_id("todo-title")
        self.empty_state = page.get_by_test_id("empty-state")
        self.logout_button = page.get_by_test_id("logout-button")

    def should_be_open(self):
        expect(self.page).to_have_url(re.compile(r"/todos$"))
        expect(self.welcome).to_be_visible()

    def add(self, title: str):
        self.new_todo.fill(title)
        self.add_button.click()

    def item(self, title: str):
        return self.items.filter(has_text=title)

    def toggle(self, title: str):
        self.item(title).get_by_test_id("toggle-todo").click()

    def delete(self, title: str):
        self.item(title).get_by_test_id("delete-todo").click()

    def logout(self):
        self.logout_button.click()
