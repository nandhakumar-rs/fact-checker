from abc import ABC, abstractmethod

from openai import AsyncOpenAI

from app.config import Settings
from app.prompts.claim_extraction import CLAIM_EXTRACTION_SYSTEM_PROMPT
from app.schemas import Claim, ClaimExtractionResult


class ClaimExtractor(ABC):
    """Interface implemented by all claim-extraction backends."""

    @abstractmethod
    async def extract(self, article: str) -> ClaimExtractionResult:
        """Extract atomic factual claims from an article."""
        raise NotImplementedError


class FakeClaimExtractor(ClaimExtractor):
    """Deterministic extractor used for local development and tests."""

    async def extract(self, article: str) -> ClaimExtractionResult:
        sentences = [
            sentence.strip()
            for sentence in article.split(".")
            if sentence.strip()
        ]

        claims = [
            Claim(
                claim_index=index,
                claim_text=f"{sentence}.",
            )
            for index, sentence in enumerate(sentences, start=1)
        ]

        return ClaimExtractionResult(claims=claims)


class OpenAIClaimExtractor(ClaimExtractor):
    """Claim extractor powered by OpenAI structured output."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str,
    ) -> None:
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model

    async def extract(self, article: str) -> ClaimExtractionResult:
        response = await self.client.responses.parse(
            model=self.model,
            input=[
                {
                    "role": "system",
                    "content": CLAIM_EXTRACTION_SYSTEM_PROMPT,
                },
              {
    "role": "user",
    "content": (
        "Extract every atomic factual assertion from the article below.\n"
        "Do not judge whether any assertion is true.\n"
        "False and unverifiable assertions must still be extracted.\n"
        "Review every sentence before producing the final list.\n\n"
        "<article>\n"
        f"{article}\n"
        "</article>"
    ),
}
            ],
            text_format=ClaimExtractionResult,
        )

        result = response.output_parsed

        if result is None:
            raise RuntimeError(
                "The model completed without a parsed claim extraction result."
            )

        return result


def build_claim_extractor(settings: Settings) -> ClaimExtractor:
    """Construct the extractor selected through application settings."""

    backend = settings.claim_extractor_backend.strip().lower()

    if backend == "fake":
        return FakeClaimExtractor()

    if backend == "openai":
        if not settings.openai_api_key:
            raise ValueError(
                "OPENAI_API_KEY is required when "
                "CLAIM_EXTRACTOR_BACKEND=openai."
            )

        return OpenAIClaimExtractor(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
        )

    raise ValueError(
        f"Unsupported claim extractor backend: {backend!r}. "
        "Expected 'fake' or 'openai'."
    )