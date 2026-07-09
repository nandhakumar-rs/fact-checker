from fastapi import FastAPI

from app.schemas import ArticleRequest, ArticleResponse


app = FastAPI(
    title="Fact Checker API",
    description="An experimental AI-powered fact-checking system.",
    version="0.1.0",
)


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Confirm that the API process is running."""

    return {
        "status": "healthy",
    }


@app.post(
    "/articles/analyze",
    response_model=ArticleResponse,
)
async def analyze_article(
    article: ArticleRequest,
) -> ArticleResponse:
    """Validate an article and return basic metadata."""

    words = article.content.split()

    return ArticleResponse(
        title=article.title,
        content=article.content,
        character_count=len(article.content),
        word_count=len(words),
    )