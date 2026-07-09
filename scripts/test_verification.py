import asyncio
import json
from pathlib import Path

from app.config import get_settings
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

    settings = get_settings()
    verifier = build_claim_verifier(settings)

    article = dataset["articles"][0]

    print(f"Article: {article['title']}")
    print()

    for expected in article["expected_claims"]:
        claim = expected["claim"]
        expected_verdict = expected["verdict"]

        result = await verifier.verify(claim)

        print(f"Claim: {claim}")
        print(f"Expected: {expected_verdict}")
        print(f"Actual: {result.verdict.value}")
        print(f"Confidence: {result.confidence:.2f}")
        print(f"Reason: {result.justification}")
        print("-" * 80)


if __name__ == "__main__":
    asyncio.run(main())