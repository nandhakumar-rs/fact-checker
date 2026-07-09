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




class VerifiedClaim(BaseModel):
    """One extracted claim together with its verification result."""

    claim_index: int = Field(
        ge=1,
        description="One-based position of the claim in the article",
    )

    claim_text: str = Field(
        min_length=3,
        max_length=1_000,
        description="The extracted atomic factual claim",
    )

    verdict: VerificationVerdict

    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Confidence in the selected verdict",
    )

    justification: str = Field(
        min_length=3,
        max_length=1_000,
        description="Short explanation for the verdict",
    )
    
    verification_latency_ms: float = Field(
        ge=0.0,
        description="Time spent verifying this individual claim",
    )


class FactCheckSummary(BaseModel):
    """Counts of each verdict in an article fact-check report."""

    supported: int = Field(ge=0)
    refuted: int = Field(ge=0)
    unverifiable: int = Field(ge=0)

class FactCheckLatency(BaseModel):
    """Latency measurements for the article fact-checking pipeline."""

    extraction_latency_ms: float = Field(
        ge=0.0,
        description="Wall-clock time spent extracting claims",
    )

    verification_wall_time_ms: float = Field(
        ge=0.0,
        description=(
            "Wall-clock time spent verifying all claims from the first "
            "verification start until the final verification completes"
        ),
    )

    verification_accumulated_ms: float = Field(
        ge=0.0,
        description="Sum of all individual claim verification durations",
    )

    average_verification_latency_ms: float = Field(
        ge=0.0,
        description="Average verification duration per claim",
    )

    pipeline_latency_ms: float = Field(
        ge=0.0,
        description="Total wall-clock duration of the complete pipeline",
    )

class ArticleFactCheckResponse(BaseModel):
    """Complete Version 4 result for one article."""

    title: str | None
    character_count: int = Field(ge=0)
    word_count: int = Field(ge=0)
    total_claims: int = Field(ge=0)
    summary: FactCheckSummary
    latency: FactCheckLatency
    
    claims: list[VerifiedClaim]