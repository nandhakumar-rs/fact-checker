from time import perf_counter

from app.schemas import (
    ArticleFactCheckResponse,
    FactCheckLatency,
    FactCheckSummary,
    VerifiedClaim,
    VerificationVerdict,
)
from app.services.claim_extractor import ClaimExtractor
from app.services.claim_verifier import ClaimVerifier


class ArticleFactChecker:
    """Coordinates claim extraction and single-pass verification."""

    def __init__(
        self,
        *,
        extractor: ClaimExtractor,
        verifier: ClaimVerifier,
    ) -> None:
        self.extractor = extractor
        self.verifier = verifier

    async def fact_check(
        self,
        *,
        title: str | None,
        content: str,
    ) -> ArticleFactCheckResponse:
        pipeline_started_at = perf_counter()

        extraction_started_at = perf_counter()

        extraction_result = await self.extractor.extract(content)

        extraction_latency_ms = self._elapsed_ms(
            extraction_started_at
        )

        verified_claims: list[VerifiedClaim] = []
        individual_verification_latencies: list[float] = []

        verification_stage_started_at = perf_counter()

        for claim in extraction_result.claims:
            verification_started_at = perf_counter()

            verification_result = await self.verifier.verify(
                claim.claim_text
            )

            verification_latency_ms = self._elapsed_ms(
                verification_started_at
            )

            individual_verification_latencies.append(
                verification_latency_ms
            )

            verified_claims.append(
                VerifiedClaim(
                    claim_index=claim.claim_index,
                    claim_text=claim.claim_text,
                    verdict=verification_result.verdict,
                    confidence=verification_result.confidence,
                    justification=verification_result.justification,
                    verification_latency_ms=(
                        verification_latency_ms
                    ),
                )
            )

        verification_wall_time_ms = self._elapsed_ms(
            verification_stage_started_at
        )

        verification_accumulated_ms = sum(
            individual_verification_latencies
        )

        if individual_verification_latencies:
            average_verification_latency_ms = (
                verification_accumulated_ms
                / len(individual_verification_latencies)
            )
        else:
            average_verification_latency_ms = 0.0

        summary = self._build_summary(verified_claims)

        pipeline_latency_ms = self._elapsed_ms(
            pipeline_started_at
        )

        latency = FactCheckLatency(
            extraction_latency_ms=extraction_latency_ms,
            verification_wall_time_ms=verification_wall_time_ms,
            verification_accumulated_ms=(
                verification_accumulated_ms
            ),
            average_verification_latency_ms=(
                average_verification_latency_ms
            ),
            pipeline_latency_ms=pipeline_latency_ms,
        )

        return ArticleFactCheckResponse(
            title=title,
            character_count=len(content),
            word_count=len(content.split()),
            total_claims=len(verified_claims),
            summary=summary,
            latency=latency,
            claims=verified_claims,
        )

    @staticmethod
    def _elapsed_ms(started_at: float) -> float:
        """Return elapsed time from the supplied start point in milliseconds."""

        elapsed_seconds = perf_counter() - started_at

        return round(elapsed_seconds * 1000, 2)

    @staticmethod
    def _build_summary(
        claims: list[VerifiedClaim],
    ) -> FactCheckSummary:
        supported = sum(
            1
            for claim in claims
            if claim.verdict == VerificationVerdict.SUPPORTED
        )

        refuted = sum(
            1
            for claim in claims
            if claim.verdict == VerificationVerdict.REFUTED
        )

        unverifiable = sum(
            1
            for claim in claims
            if claim.verdict == VerificationVerdict.UNVERIFIABLE
        )

        return FactCheckSummary(
            supported=supported,
            refuted=refuted,
            unverifiable=unverifiable,
        )