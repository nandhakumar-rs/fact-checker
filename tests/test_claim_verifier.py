import pytest

from app.schemas import VerificationVerdict
from app.services.claim_verifier import FakeClaimVerifier


@pytest.mark.asyncio
async def test_fake_verifier_supports_known_true_claim() -> None:
    verifier = FakeClaimVerifier()

    result = await verifier.verify(
        "The Earth orbits the Sun."
    )

    assert result.verdict == VerificationVerdict.SUPPORTED
    assert result.confidence == 0.99
    assert "Sun" in result.justification


@pytest.mark.asyncio
async def test_fake_verifier_refutes_known_false_claim() -> None:
    verifier = FakeClaimVerifier()

    result = await verifier.verify(
        "Apollo 11 landed on Mars."
    )

    assert result.verdict == VerificationVerdict.REFUTED
    assert result.confidence == 0.99
    assert "Moon" in result.justification


@pytest.mark.asyncio
async def test_fake_verifier_abstains_for_unknown_claim() -> None:
    verifier = FakeClaimVerifier()

    result = await verifier.verify(
        "Northstar Labs increased revenue by 42 percent last year."
    )

    assert result.verdict == VerificationVerdict.UNVERIFIABLE
    assert 0.0 <= result.confidence <= 1.0