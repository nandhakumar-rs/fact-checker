import asyncio
import json
from pathlib import Path

from app.config import get_settings
from app.services.article_fact_checker import ArticleFactChecker
from app.services.claim_extractor import build_claim_extractor
from app.services.claim_verifier import build_claim_verifier


async def main() -> None:
    dataset_path = Path(
        "data/starter_fact_check_articles.json"
    )

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {dataset_path.resolve()}"
        )

    dataset = json.loads(
        dataset_path.read_text(encoding="utf-8")
    )

    article_data = dataset["articles"][0]

    settings = get_settings()

    fact_checker = ArticleFactChecker(
        extractor=build_claim_extractor(settings),
        verifier=build_claim_verifier(settings),
    )

    result = await fact_checker.fact_check(
        title=article_data["title"],
        content=article_data["content"],
    )

    print(f"Article: {result.title}")
    print(f"Total claims: {result.total_claims}")
    print()

    print(
        "Summary: "
        f"{result.summary.supported} supported, "
        f"{result.summary.refuted} refuted, "
        f"{result.summary.unverifiable} unverifiable"
    )

    print()

    for claim in result.claims:
        print(f"{claim.claim_index}. {claim.claim_text}")
        print(f"   Verdict: {claim.verdict.value}")
        print(f"   Confidence: {claim.confidence:.2f}")
        print(f"   Reason: {claim.justification}")
        print()


if __name__ == "__main__":
    asyncio.run(main())