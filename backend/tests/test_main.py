from fastapi.testclient import TestClient

import main
from main import Settings, create_app


def test_health_endpoint_returns_running_message() -> None:
    client = TestClient(create_app(Settings()))

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.text == "Portfolio Backend is running!"


def test_contact_rejects_submission_when_email_is_disabled(caplog) -> None:
    caplog.set_level("INFO", logger="portfolio")
    client = TestClient(create_app(Settings()))

    response = client.post(
        "/api/contact",
        json={
            "name": "Jane Doe",
            "email": "jane@example.com",
            "message": "I would like to discuss a project.",
        },
    )

    assert response.status_code == 503
    assert response.json() == {
        "success": False,
        "message": "The contact form is temporarily unavailable. Please try again later.",
    }
    assert "I would like to discuss a project." not in caplog.text
    assert "jane@example.com" not in caplog.text
    assert "email delivery is disabled" in caplog.text
    assert "Request completed method=POST path=/api/contact status=503" in caplog.text


def test_contact_validation_keeps_response_shape() -> None:
    client = TestClient(create_app(Settings()))

    response = client.post(
        "/api/contact",
        json={"name": "J", "email": "invalid", "message": "short"},
    )

    assert response.status_code == 400
    assert response.json()["success"] is False
    assert isinstance(response.json()["message"], str)


def test_contact_sends_email_when_enabled(monkeypatch) -> None:
    email_calls = []
    monkeypatch.setattr(
        main,
        "send_contact_email",
        lambda request, settings: email_calls.append((request, settings)),
    )
    settings = Settings(mail_enabled=True)
    client = TestClient(create_app(settings))

    response = client.post(
        "/api/contact",
        json={
            "name": "Jane Doe",
            "email": "jane@example.com",
            "message": "I would like to discuss a project.",
        },
    )

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert len(email_calls) == 1


def test_contact_rejects_honeypot_submission() -> None:
    client = TestClient(create_app(Settings(mail_enabled=True)))

    response = client.post(
        "/api/contact",
        json={
            "name": "Jane Doe",
            "email": "jane@example.com",
            "message": "I would like to discuss a project.",
            "website": "filled-by-bot.example",
        },
    )

    assert response.status_code == 400
    assert response.json()["success"] is False


def test_contact_rate_limit_returns_429(monkeypatch) -> None:
    monkeypatch.setattr(main, "send_contact_email", lambda _request, _settings: None)
    client = TestClient(create_app(Settings(mail_enabled=True)))
    payload = {
        "name": "Jane Doe",
        "email": "jane@example.com",
        "message": "I would like to discuss a project.",
    }

    for _ in range(5):
        response = client.post("/api/contact", json=payload)
        assert response.status_code == 200

    response = client.post("/api/contact", json=payload)

    assert response.status_code == 429
    assert response.json()["success"] is False


def test_contact_smtp_failure_returns_503(monkeypatch) -> None:
    def fail_to_send(_request, _settings) -> None:
        raise RuntimeError("SMTP is not configured")

    monkeypatch.setattr(main, "send_contact_email", fail_to_send)
    client = TestClient(create_app(Settings(mail_enabled=True)))

    response = client.post(
        "/api/contact",
        json={
            "name": "Jane Doe",
            "email": "jane@example.com",
            "message": "I would like to discuss a project.",
        },
    )

    assert response.status_code == 503
    assert response.json()["success"] is False
