import asyncio
import json
from pathlib import Path

from app.config import get_settings
from app.services.claim_extractor import build_claim_extractor


async def main() -> None:
    dataset_path = Path("data/starter_fact_check_articles.json")

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {dataset_path.resolve()}"
        )

    dataset = json.loads(
        dataset_path.read_text(encoding="utf-8")
    )

    article = dataset["articles"][0]

    settings = get_settings()
    extractor = build_claim_extractor(settings)

    result = await extractor.extract(article["content"])

    print(f"Article: {article['title']}")
    print()

    for claim in result.claims:
        print(f"{claim.claim_index}. {claim.claim_text}")


if __name__ == "__main__":
    asyncio.run(main())