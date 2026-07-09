"""Tests for article fact-checking service behavior."""

import pytest

from app.schemas import (
    Claim,
    ClaimExtractionResult,
    ClaimVerificationResult,
    VerificationVerdict,
)
from app.services.article_fact_checker import ArticleFactChecker
from app.services.claim_extractor import ClaimExtractor
from app.services.claim_verifier import ClaimVerifier


class StubExtractor(ClaimExtractor):
    """Returns a fixed set of extracted claims."""

    async def extract(self, article: str) -> ClaimExtractionResult:
        return ClaimExtractionResult(
            claims=[
                Claim(
                    claim_index=1,
                    claim_text="The Earth orbits the Sun.",
                ),
                Claim(
                    claim_index=2,
                    claim_text="Apollo 11 landed on Mars.",
                ),
                Claim(
                    claim_index=3,
                    claim_text=(
                        "Northstar Labs increased revenue last year."
                    ),
                ),
            ]
        )


class StubVerifier(ClaimVerifier):
    """Returns predictable results based on the claim text."""

    async def verify(self, claim: str) -> ClaimVerificationResult:
        if claim == "The Earth orbits the Sun.":
            return ClaimVerificationResult(
                verdict=VerificationVerdict.SUPPORTED,
                confidence=0.99,
                justification="Earth orbits the Sun.",
            )

        if claim == "Apollo 11 landed on Mars.":
            return ClaimVerificationResult(
                verdict=VerificationVerdict.REFUTED,
                confidence=0.99,
                justification="Apollo 11 landed on the Moon.",
            )

        return ClaimVerificationResult(
            verdict=VerificationVerdict.UNVERIFIABLE,
            confidence=0.75,
            justification="There is not enough reliable information.",
        )

class EmptyExtractor(ClaimExtractor):
    """Returns no claims to validate empty verification latency behavior."""

    async def extract(self, article: str) -> ClaimExtractionResult:
        return ClaimExtractionResult(claims=[])


@pytest.mark.asyncio
async def test_fact_checker_extracts_and_verifies_all_claims() -> None:
    service = ArticleFactChecker(
        extractor=StubExtractor(),
        verifier=StubVerifier(),
    )

    content = (
        "The Earth orbits the Sun. "
        "Apollo 11 landed on Mars. "
        "Northstar Labs increased revenue last year."
    )

    result = await service.fact_check(
        title="Test article",
        content=content,
    )

    assert result.title == "Test article"
    assert result.total_claims == 3
    assert len(result.claims) == 3

    assert result.claims[0].verdict == (
        VerificationVerdict.SUPPORTED
    )

    assert result.claims[1].verdict == (
        VerificationVerdict.REFUTED
    )

    assert result.claims[2].verdict == (
        VerificationVerdict.UNVERIFIABLE
    )

    assert result.latency.extraction_latency_ms >= 0.0
    assert result.latency.verification_wall_time_ms >= 0.0
    assert result.latency.verification_accumulated_ms >= 0.0
    assert result.latency.average_verification_latency_ms >= 0.0
    assert result.latency.pipeline_latency_ms >= 0.0

    accumulated = sum(
        claim.verification_latency_ms
        for claim in result.claims
    )
    average = accumulated / len(result.claims)

    assert result.latency.verification_accumulated_ms == (
        accumulated
    )
    assert result.latency.average_verification_latency_ms == (
        average
    )


@pytest.mark.asyncio
async def test_fact_checker_builds_correct_summary() -> None:
    service = ArticleFactChecker(
        extractor=StubExtractor(),
        verifier=StubVerifier(),
    )

    result = await service.fact_check(
        title=None,
        content=(
            "This content is long enough for the service test."
        ),
    )

    assert result.summary.supported == 1
    assert result.summary.refuted == 1
    assert result.summary.unverifiable == 1

    assert result.total_claims == (
        result.summary.supported
        + result.summary.refuted
        + result.summary.unverifiable
    )


@pytest.mark.asyncio
async def test_fact_checker_sets_zero_verification_average_with_no_claims(
) -> None:
    service = ArticleFactChecker(
        extractor=EmptyExtractor(),
        verifier=StubVerifier(),
    )

    result = await service.fact_check(
        title="No claims article",
        content=(
            "This article text is long enough but intentionally "
            "contains no verifiable atomic statements."
        ),
    )

    assert result.total_claims == 0
    assert result.claims == []
    assert result.summary.supported == 0
    assert result.summary.refuted == 0
    assert result.summary.unverifiable == 0

    assert result.latency.verification_accumulated_ms == 0
    assert result.latency.average_verification_latency_ms == 0
    assert result.latency.verification_wall_time_ms >= 0.0
