from abc import ABC, abstractmethod

from openai import AsyncOpenAI

from app.config import Settings
from app.prompts.claim_verification import (
    CLAIM_VERIFICATION_SYSTEM_PROMPT,
)
from app.schemas import (
    ClaimVerificationResult,
    VerificationVerdict,
)


class ClaimVerifier(ABC):
    """Interface implemented by all claim-verification backends."""

    @abstractmethod
    async def verify(self, claim: str) -> ClaimVerificationResult:
        """Verify one atomic factual claim."""
        raise NotImplementedError


class FakeClaimVerifier(ClaimVerifier):
    """
    Deterministic verifier used for local development.

    This is not a real fact checker. It recognizes only a few predefined
    examples so the rest of the application can be tested without an API call.
    """

    KNOWN_RESULTS: dict[str, ClaimVerificationResult] = {
        "The Earth orbits the Sun.": ClaimVerificationResult(
            verdict=VerificationVerdict.SUPPORTED,
            confidence=0.99,
            justification=(
                "Earth travels around the Sun in an approximately "
                "year-long orbit."
            ),
        ),
        "Apollo 11 landed on Mars.": ClaimVerificationResult(
            verdict=VerificationVerdict.REFUTED,
            confidence=0.99,
            justification=(
                "Apollo 11 landed on the Moon, not Mars."
            ),
        ),
    }

    async def verify(self, claim: str) -> ClaimVerificationResult:
        normalized_claim = claim.strip()

        known_result = self.KNOWN_RESULTS.get(normalized_claim)

        if known_result is not None:
            return known_result.model_copy(deep=True)

        return ClaimVerificationResult(
            verdict=VerificationVerdict.UNVERIFIABLE,
            confidence=0.8,
            justification=(
                "The fake verifier has no predefined evidence for this claim."
            ),
        )


class OpenAIClaimVerifier(ClaimVerifier):
    """Claim verifier powered by OpenAI structured output."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str,
    ) -> None:
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model

    async def verify(self, claim: str) -> ClaimVerificationResult:
        response = await self.client.responses.parse(
            model=self.model,
            input=[
                {
                    "role": "system",
                    "content": CLAIM_VERIFICATION_SYSTEM_PROMPT,
                },
                {
                    "role": "user",
                    "content": (
                        "Verify the factual claim below.\n\n"
                        "<claim>\n"
                        f"{claim}\n"
                        "</claim>"
                    ),
                },
            ],
            text_format=ClaimVerificationResult,
        )

        result = response.output_parsed

        if result is None:
            raise RuntimeError(
                "The model completed without a parsed verification result."
            )

        return result


def build_claim_verifier(settings: Settings) -> ClaimVerifier:
    """Construct the verifier selected through application settings."""

    backend = settings.claim_verifier_backend.strip().lower()

    if backend == "fake":
        return FakeClaimVerifier()

    if backend == "openai":
        if not settings.openai_api_key:
            raise ValueError(
                "OPENAI_API_KEY is required when "
                "CLAIM_VERIFIER_BACKEND=openai."
            )

        return OpenAIClaimVerifier(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
        )

    raise ValueError(
        f"Unsupported claim verifier backend: {backend!r}. "
        "Expected 'fake' or 'openai'."
    )