from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
    }


def test_analyze_article() -> None:
    payload = {
        "title": "Moon landing",
        "content": (
            "Apollo 11 landed on the Moon in July 1969. "
            "Neil Armstrong was the first person to walk on the Moon."
        ),
    }

    response = client.post(
        "/articles/analyze",
        json=payload,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["title"] == payload["title"]
    assert data["content"] == payload["content"]
    assert data["character_count"] == len(payload["content"])
    assert data["word_count"] == len(payload["content"].split())


def test_analyze_article_without_title() -> None:
    payload = {
        "content": (
            "This article has enough content to pass "
            "the minimum length validation rule."
        ),
    }

    response = client.post(
        "/articles/analyze",
        json=payload,
    )

    assert response.status_code == 200
    assert response.json()["title"] is None


def test_rejects_short_article() -> None:
    payload = {
        "title": "Invalid article",
        "content": "Too short",
    }

    response = client.post(
        "/articles/analyze",
        json=payload,
    )

    assert response.status_code == 422


def test_rejects_missing_content() -> None:
    payload = {
        "title": "Missing content",
    }

    response = client.post(
        "/articles/analyze",
        json=payload,
    )

    assert response.status_code == 422