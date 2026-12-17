from typing import Any

from fastapi.testclient import TestClient
from httpx import Response


def test_list_tickets_empty(client: TestClient) -> None:
    response = client.get("/tickets")
    assert response.status_code == 200
    assert response.json() == []


def test_create_ticket(client: TestClient) -> None:
    response = client.post("/tickets", json={"title": "Test ticket"})
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Test ticket"
    assert body["id"] is not None

def make_ticket(client: TestClient, **overrides: str) -> dict[str, Any]:
    payload = {"title": "Fix login bug", **overrides}
    response = client.post("/tickets", json=payload)
    assert response.status_code == 201
    return response.json()


def test_create_ticket_applies_defaults(client: TestClient) -> None:
    ticket = make_ticket(client)
    assert ticket["status"] == "open"
    assert ticket["priority"] == "medium"


def test_create_ticket_without_title_is_rejected(client: TestClient) -> None:
    response = client.post("/tickets", json={"priority": "high"})
    assert response.status_code == 422


def test_get_ticket(client: TestClient) -> None:
    created = make_ticket(client)
    response = client.get(f"/tickets/{created['id']}")
    assert response.status_code == 200
    assert response.json()["title"] == "Fix login bug"


def test_get_missing_ticket_returns_404(client: TestClient) -> None:
    response = client.get("/tickets/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Ticket not found"}


def test_patch_changes_only_sent_fields(client: TestClient) -> None:
    created = make_ticket(client, priority="low")
    response = client.patch(f"/tickets/{created['id']}", json={"status": "in_progress"})
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "in_progress"   # changed
    assert body["priority"] == "low"         # untouched
    assert body["title"] == "Fix login bug"  # untouched


def test_patch_missing_ticket_returns_404(client: TestClient) -> None:
    response = client.patch("/tickets/999", json={"status": "in_progress"})
    assert response.status_code == 404

def make_user(client: TestClient, email: str = "ana@example.com") -> dict[str, Any]:
    response = client.post(
        "/auth/register",
        json={"name": "Ana", "email": email, "password": "correct-horse-battery"},
    )
    assert response.status_code == 201
    return response.json() 

def test_delete_ticket(client: TestClient, admin_headers: dict[str, str]) -> None:
    ticket = make_ticket(client)
    resp = client.delete(f"/tickets/{ticket['id']}", headers=admin_headers)
    assert resp.status_code == 204
    
def test_delete_missing_ticket_returns_404(client: TestClient, admin_headers: dict[str, str]) -> None:
    response = client.delete("/tickets/999", headers=admin_headers)
    assert response.status_code == 404


def test_filter_by_status(client: TestClient) -> None:
    make_ticket(client, title="Ticket one", status="open")
    make_ticket(client, title="Ticket two", status="open")
    make_ticket(client, title="Ticket three", status="in_progress")

    response = client.get("/tickets", params={"status": "open"})
    assert response.status_code == 200
    titles = [t["title"] for t in response.json()]
    assert titles == ["Ticket one", "Ticket two"]


def test_filters_combine_with_and(client: TestClient) -> None:
    make_ticket(client, title="Ticket one", status="open", priority="high")
    make_ticket(client, title="Ticket two", status="open", priority="low")

    response = client.get("/tickets", params={"status": "open", "priority": "high"})
    assert [t["title"] for t in response.json()] == ["Ticket one"]


def test_pagination_limit_and_offset(client: TestClient) -> None:
    for n in range(1, 6):
        make_ticket(client, title=f"Ticket {n}")

    response = client.get("/tickets", params={"limit": 2, "offset": 2})
    assert response.status_code == 200
    assert [t["title"] for t in response.json()] == ["Ticket 3", "Ticket 4"]


def test_limit_zero_is_rejected(client: TestClient) -> None:
    response = client.get("/tickets", params={"limit": 0})
    assert response.status_code == 422


def test_create_comment(client: TestClient) -> None:
    ticket = make_ticket(client)
    user = make_user(client)

    response = client.post(
        f"/tickets/{ticket['id']}/comments",
        json={"body": "Looking into it", "author_id": user["id"]},
    )
    assert response.status_code == 201, response.json()
    assert response.json()["body"] == "Looking into it"

    listed = client.get(f"/tickets/{ticket['id']}/comments")
    assert len(listed.json()) == 1

def test_comment_on_missing_ticket_returns_404(client: TestClient) -> None:
    response = client.post(
        "/tickets/999/comments",
        json={"body": "Hello", "author_id": 1},
    )
    assert response.status_code == 404

def test_register_does_not_return_password(client: TestClient) -> None:
    user = make_user(client)
    assert "password" not in user
    assert "hashed_password" not in user


def test_register_duplicate_email_returns_409(client: TestClient) -> None:
    make_user(client, email="ana@example.com")
    response = client.post(
        "/auth/register",
        json={"name": "Other", "email": "ana@example.com", "password": "another-long-password"},
    )
    assert response.status_code == 409
    
def login(
    client: TestClient,
    email: str = "ana@example.com",
    password: str = "correct-horse-battery",
) -> Response:
    return client.post("/auth/login", data={"username": email, "password": password})


def test_login_returns_token(client: TestClient) -> None:
    make_user(client)
    response = login(client)
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_login_wrong_password_returns_401(client: TestClient) -> None:
    make_user(client)
    assert login(client, password="not-the-password").status_code == 401


def test_me_without_token_returns_401(client: TestClient) -> None:
    assert client.get("/auth/me").status_code == 401


def test_me_with_token_returns_user(client: TestClient) -> None:
    make_user(client)
    token = login(client).json()["access_token"]
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["email"] == "ana@example.com"

def test_closing_ticket_sets_resolved_at(client: TestClient) -> None:
    ticket = make_ticket(client)
    assert ticket["resolved_at"] is None

    response = client.patch(f"/tickets/{ticket['id']}", json={"status": "closed"})

    assert response.status_code == 200
    assert response.json()["resolved_at"] is not None

def test_stats_empty(client: TestClient) -> None:
    response = client.get("/stats")

    assert response.status_code == 200
    assert response.json() == {"tickets_by_status": {}, "avg_resolution_hours": None}


def test_stats_counts_and_average(client: TestClient) -> None:
    first = make_ticket(client)
    make_ticket(client)
    client.patch(f"/tickets/{first['id']}", json={"status": "closed"})

    data = client.get("/stats").json()

    assert data["tickets_by_status"] == {"open": 1, "closed": 1}
    assert data["avg_resolution_hours"] is not None