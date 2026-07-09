from fastapi import Depends, FastAPI, HTTPException, status

from app.config import Settings, get_settings
from app.schemas import (
    ArticleAnalysisResponse,
    ArticleRequest,
    ClaimExtractionResult,
)
from app.services.claim_extractor import (
    ClaimExtractor,
    build_claim_extractor,
)


from app.services.claim_verifier import (
    ClaimVerifier,
    build_claim_verifier,
)

from app.schemas import (
    ArticleAnalysisResponse,
    ArticleFactCheckResponse,
    ArticleRequest,
    ClaimExtractionResult,
    ClaimVerificationRequest,
    ClaimVerificationResponse,
)

from app.services.article_fact_checker import ArticleFactChecker




app = FastAPI(
    title="Fact Checker API",
    description="An experimental AI-powered fact-checking system.",
    version="0.4.0"
)

def get_claim_verifier(
    settings: Settings = Depends(get_settings),
) -> ClaimVerifier:
    """Build the configured claim verifier."""

    return build_claim_verifier(settings)

def get_claim_extractor(
    settings: Settings = Depends(get_settings),
) -> ClaimExtractor:
    """Build the configured claim extractor."""

    return build_claim_extractor(settings)

def get_article_fact_checker(
    extractor: ClaimExtractor = Depends(get_claim_extractor),
    verifier: ClaimVerifier = Depends(get_claim_verifier),
) -> ArticleFactChecker:
    """Build the service that coordinates extraction and verification."""

    return ArticleFactChecker(
        extractor=extractor,
        verifier=verifier,
    )

@app.post(
    "/claims/verify",
    response_model=ClaimVerificationResponse,
)
async def verify_claim(
    request: ClaimVerificationRequest,
    verifier: ClaimVerifier = Depends(get_claim_verifier),
) -> ClaimVerificationResponse:
    try:
        result = await verifier.verify(request.claim)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Claim verification service failed.",
        ) from exc

    return ClaimVerificationResponse(
        claim=request.claim,
        verdict=result.verdict,
        confidence=result.confidence,
        justification=result.justification,
    )


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {
        "status": "healthy",
    }


@app.post(
    "/articles/analyze",
    response_model=ArticleAnalysisResponse,
)
async def analyze_article(
    article: ArticleRequest,
    extractor: ClaimExtractor = Depends(get_claim_extractor),
) -> ArticleAnalysisResponse:
    try:
        result: ClaimExtractionResult = await extractor.extract(
            article.content
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Claim extraction service failed.",
        ) from exc

    return ArticleAnalysisResponse(
        title=article.title,
        character_count=len(article.content),
        word_count=len(article.content.split()),
        claims=result.claims,
    )


@app.post(
    "/articles/fact-check",
    response_model=ArticleFactCheckResponse,
)
async def fact_check_article(
    article: ArticleRequest,
    fact_checker: ArticleFactChecker = Depends(
        get_article_fact_checker
    ),
) -> ArticleFactCheckResponse:
    try:
        return await fact_checker.fact_check(
            title=article.title,
            content=article.content,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Article fact-checking failed.",
        ) from exc