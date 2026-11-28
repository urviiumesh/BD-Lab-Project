from ingestion.providers.public_data import fetch_prices


def test_demo_provider_is_explicit_and_deterministic():
    frame_a, meta_a = fetch_prices("SPY", mode="demo", days=20)
    frame_b, meta_b = fetch_prices("SPY", mode="demo", days=20)
    assert len(frame_a) == 20
    assert meta_a["is_demo"] is True
    assert meta_a["is_fallback"] is False
    assert meta_a["origin"] == "intentional_demo"
    assert frame_a.close.equals(frame_b.close)
    assert set(["date", "symbol", "close"]).issubset(frame_a.columns)
