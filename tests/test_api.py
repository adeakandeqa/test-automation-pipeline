import pytest

pytestmark = pytest.mark.api


@pytest.mark.smoke
def test_health_check(anon_api):
    resp = anon_api.get("/api/health")
    assert resp.status == 200
    assert resp.json() == {"status": "ok"}


def test_api_login_with_bad_credentials_is_rejected(anon_api):
    resp = anon_api.post("/api/login", data={"username": "demo", "password": "nope"})
    assert resp.status == 401


def test_todos_require_authentication(anon_api):
    resp = anon_api.get("/api/todos")
    assert resp.status == 401


@pytest.mark.smoke
def test_create_and_list_todo(api):
    created = api.post("/api/todos", data={"title": "Learn Jenkins"})
    assert created.status == 201
    body = created.json()
    assert body["title"] == "Learn Jenkins"
    assert body["done"] is False

    listed = api.get("/api/todos").json()
    assert [t["title"] for t in listed] == ["Learn Jenkins"]


@pytest.mark.parametrize(
    "payload, error",
    [
        ({}, "title is required"),
        ({"title": "   "}, "title is required"),
        ({"title": "x" * 101}, "title must be 100 characters or fewer"),
    ],
    ids=["missing-title", "blank-title", "title-too-long"],
)
def test_create_todo_validation(api, payload, error):
    resp = api.post("/api/todos", data=payload)
    assert resp.status == 400
    assert resp.json()["error"] == error


def test_title_at_max_length_is_accepted(api):
    resp = api.post("/api/todos", data={"title": "x" * 100})
    assert resp.status == 201


def test_mark_todo_done(api):
    todo_id = api.post("/api/todos", data={"title": "Ship it"}).json()["id"]

    resp = api.patch(f"/api/todos/{todo_id}", data={"done": True})

    assert resp.status == 200
    assert resp.json()["done"] is True


def test_delete_todo(api):
    todo_id = api.post("/api/todos", data={"title": "Temporary"}).json()["id"]

    assert api.delete(f"/api/todos/{todo_id}").status == 204
    assert api.get("/api/todos").json() == []


def test_delete_missing_todo_returns_404(api):
    assert api.delete("/api/todos/99999").status == 404
