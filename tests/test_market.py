from app.market import (
    SYMBOLS,
    SyntheticMarket,
    price_limits,
    round_down,
    round_up,
    tick_size,
)


def test_tick_bands():
    assert tick_size(5_000) == 10
    assert tick_size(9_990) == 10
    assert tick_size(10_000) == 50
    assert tick_size(49_950) == 50
    assert tick_size(50_000) == 100
    assert tick_size(122_300) == 100


def test_rounding_and_limits():
    assert round_down(24_267) == 24_250
    assert round_up(24_267) == 24_300
    upper, lower = price_limits(24_250, 0.07)
    assert upper == 25_900
    assert lower == 22_600


def test_synthetic_market_is_deterministic_and_valid():
    first = SyntheticMarket(seed=7, sessions=80).bars()
    second = SyntheticMarket(seed=7, sessions=80).bars()
    assert first.keys() == SYMBOLS.keys() == second.keys()

    for symbol, bars in first.items():
        assert len(bars) == 80
        assert [bar.close for bar in bars] == [bar.close for bar in second[symbol]]
        previous = None
        for bar in bars:
            assert bar.low <= min(bar.open, bar.close)
            assert bar.high >= max(bar.open, bar.close)
            assert bar.volume > 0
            if previous is not None:
                upper, lower = price_limits(previous, 0.07)
                assert lower <= bar.open <= upper
                assert lower <= bar.close <= upper
            previous = bar.close
