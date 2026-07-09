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
        description="Article text to fact-check",
    )


class ArticleResponse(BaseModel):
    """Response returned after basic article analysis."""

    title: str | None
    content: str
    character_count: int
    word_count: int