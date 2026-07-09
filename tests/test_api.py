from fastapi.testclient import TestClient

from app.main import app, get_claim_extractor
from app.schemas import Claim, ClaimExtractionResult
from app.services.claim_extractor import ClaimExtractor

from app.main import (
    app,
    get_claim_extractor,
    get_claim_verifier,
)

from app.schemas import (
    Claim,
    ClaimExtractionResult,
    ClaimVerificationResult,
    VerificationVerdict,
)

from app.services.claim_verifier import ClaimVerifier


class TestClaimExtractor(ClaimExtractor):
    """Predictable extractor used only in API tests."""

    async def extract(self, article: str) -> ClaimExtractionResult:
        return ClaimExtractionResult(
            claims=[
                Claim(
                    claim_index=1,
                    claim_text=(
                        "Apollo 11 landed on the Moon in July 1969."
                    ),
                ),
                Claim(
                    claim_index=2,
                    claim_text=(
                        "Neil Armstrong was the first person "
                        "to walk on the Moon."
                    ),
                ),
            ]
        )

class TestClaimVerifier(ClaimVerifier):
    """Predictable verifier used only in API tests."""

    async def verify(self, claim: str) -> ClaimVerificationResult:
        return ClaimVerificationResult(
            verdict=VerificationVerdict.SUPPORTED,
            confidence=0.91,
            justification="The test verifier supports this claim.",
        )

def override_claim_verifier() -> ClaimVerifier:
    return TestClaimVerifier()

def override_claim_extractor() -> ClaimExtractor:
    return TestClaimExtractor()


app.dependency_overrides[get_claim_extractor] = override_claim_extractor
app.dependency_overrides[get_claim_verifier] = (
    override_claim_verifier
)

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
    }


def test_analyze_article_returns_extracted_claims() -> None:
    payload = {
        "title": "Moon landing",
        "content": (
            "Apollo 11 landed on the Moon in July 1969. "
            "Neil Armstrong was the first person to walk on the Moon. "
            "The mission was one of humanity's greatest achievements."
        ),
    }

    response = client.post(
        "/articles/analyze",
        json=payload,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["title"] == payload["title"]
    assert data["character_count"] == len(payload["content"])
    assert data["word_count"] == len(payload["content"].split())

    assert data["claims"] == [
        {
            "claim_index": 1,
            "claim_text": (
                "Apollo 11 landed on the Moon in July 1969."
            ),
        },
        {
            "claim_index": 2,
            "claim_text": (
                "Neil Armstrong was the first person "
                "to walk on the Moon."
            ),
        },
    ]


def test_analyze_article_without_title() -> None:
    payload = {
        "content": (
            "Apollo 11 landed on the Moon in July 1969. "
            "Neil Armstrong walked on the Moon."
        ),
    }

    response = client.post(
        "/articles/analyze",
        json=payload,
    )

    assert response.status_code == 200
    assert response.json()["title"] is None


def test_rejects_short_article() -> None:
    response = client.post(
        "/articles/analyze",
        json={
            "title": "Invalid",
            "content": "Too short",
        },
    )

    assert response.status_code == 422


def test_rejects_missing_content() -> None:
    response = client.post(
        "/articles/analyze",
        json={
            "title": "Missing content",
        },
    )

    assert response.status_code == 422


def test_verify_claim_returns_structured_verdict() -> None:
    payload = {
        "claim": "The Earth orbits the Sun.",
    }

    response = client.post(
        "/claims/verify",
        json=payload,
    )

    assert response.status_code == 200

    assert response.json() == {
        "claim": "The Earth orbits the Sun.",
        "verdict": "SUPPORTED",
        "confidence": 0.91,
        "justification": (
            "The test verifier supports this claim."
        ),
    }


def test_verify_claim_rejects_short_input() -> None:
    response = client.post(
        "/claims/verify",
        json={
            "claim": "No",
        },
    )

    assert response.status_code == 422


def test_verify_claim_rejects_missing_input() -> None:
    response = client.post(
        "/claims/verify",
        json={},
    )

    assert response.status_code == 422