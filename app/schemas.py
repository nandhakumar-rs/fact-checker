from pydantic import BaseModel, Field
from enum import Enum
from pydantic import BaseModel, Field

class ArticleRequest(BaseModel):
    """Input accepted by the article analysis endpoint."""

    title: str | None = Field(
        default=None,
        max_length=300,
        description="Optional title of the article",
    )

    content: str = Field(
        min_length=20,
        max_length=50_000,
        description="Article text from which factual claims will be extracted",
    )


class Claim(BaseModel):
    """One atomic factual claim extracted from an article."""

    claim_index: int = Field(
        ge=1,
        description="One-based position of the claim in the extracted list",
    )

    claim_text: str = Field(
        min_length=3,
        max_length=1_000,
        description="A single independently verifiable factual statement",
    )


class ClaimExtractionResult(BaseModel):
    """Structured result returned by the claim extractor."""

    claims: list[Claim] = Field(
        default_factory=list,
        description="Atomic factual claims found in the article",
    )


class ArticleAnalysisResponse(BaseModel):
    """API response containing article metadata and extracted claims."""

    title: str | None
    character_count: int
    word_count: int
    claims: list[Claim]


class VerificationVerdict(str, Enum):
    """Allowed verdicts produced by a claim verifier."""

    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    UNVERIFIABLE = "UNVERIFIABLE"


class ClaimVerificationRequest(BaseModel):
    """Input accepted by the single-claim verification endpoint."""

    claim: str = Field(
        min_length=3,
        max_length=1_000,
        description="One atomic factual claim to verify",
    )


class ClaimVerificationResult(BaseModel):
    """Structured output produced by a verifier."""

    verdict: VerificationVerdict

    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Confidence that the selected verdict is appropriate",
    )

    justification: str = Field(
        min_length=3,
        max_length=1_000,
        description="Short explanation supporting the verdict",
    )


class ClaimVerificationResponse(BaseModel):
    """API response for one verified claim."""

    claim: str
    verdict: VerificationVerdict
    confidence: float
    justification: str