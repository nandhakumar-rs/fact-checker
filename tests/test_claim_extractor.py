import pytest

from app.services.claim_extractor import FakeClaimExtractor


@pytest.mark.asyncio
async def test_fake_extractor_splits_sentences() -> None:
    extractor = FakeClaimExtractor()

    result = await extractor.extract(
        "Earth orbits the Sun. The Moon orbits Earth."
    )

    assert len(result.claims) == 2

    assert result.claims[0].claim_index == 1
    assert result.claims[0].claim_text == "Earth orbits the Sun."

    assert result.claims[1].claim_index == 2
    assert result.claims[1].claim_text == "The Moon orbits Earth."


@pytest.mark.asyncio
async def test_fake_extractor_ignores_empty_segments() -> None:
    extractor = FakeClaimExtractor()

    result = await extractor.extract(
        "Earth orbits the Sun... The Moon orbits Earth."
    )

    assert len(result.claims) == 2