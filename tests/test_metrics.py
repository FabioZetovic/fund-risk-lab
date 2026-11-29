import math

import pandas as pd
import pytest

from fund_risk_lab.metrics import (
    annualised_volatility,
    drawdown_by_fund,
    historical_var,
    max_drawdown,
    mrm_class,
    var_by_fund,
    volatility_by_fund,
)


def test_constant_returns_give_zero_volatility():
    # Not exactly 0: 0.01 has no exact binary form, so tiny rounding noise remains.
    assert annualised_volatility(pd.Series([0.01] * 10)) == pytest.approx(0, abs=1e-12)


def test_known_volatility():
    # mean = 0, deviations = +-0.01
    # sample variance = (0.01^2 + 0.01^2) / (2 - 1) = 0.0002
    # weekly vol = sqrt(0.0002) = 0.014142..., annual = weekly * sqrt(52)
    expected = math.sqrt(0.0002) * math.sqrt(52)
    assert annualised_volatility(pd.Series([0.01, -0.01])) == pytest.approx(expected)
    assert expected == pytest.approx(0.10198, abs=1e-5)


def test_uses_sample_not_population_std():
    returns = pd.Series([0.02, 0.0, -0.02, 0.0])
    sample = returns.std(ddof=1) * math.sqrt(52)
    population = returns.std(ddof=0) * math.sqrt(52)
    assert annualised_volatility(returns) == pytest.approx(sample)
    assert annualised_volatility(returns) != pytest.approx(population)


@pytest.mark.parametrize("returns", [[], [0.05]])
def test_fewer_than_two_returns_gives_nan(returns):
    assert math.isnan(annualised_volatility(pd.Series(returns, dtype=float)))


def test_custom_periods_per_year():
    returns = pd.Series([0.01, -0.01])
    weekly = annualised_volatility(returns, periods_per_year=1)
    assert annualised_volatility(returns, periods_per_year=12) == pytest.approx(
        weekly * math.sqrt(12)
    )


def test_volatility_by_fund_keeps_funds_apart():
    weekly = pd.DataFrame(
        {
            "fund_id": ["calm", "calm", "calm", "wild", "wild", "single"],
            "weekly_return": [0.01, 0.01, 0.01, 0.05, -0.05, 0.03],
        }
    )
    result = volatility_by_fund(weekly).set_index("fund_id")

    assert result.loc["calm", "volatility"] == pytest.approx(0, abs=1e-12)
    assert result.loc["wild", "volatility"] == pytest.approx(
        math.sqrt(0.005) * math.sqrt(52)
    )
    assert math.isnan(result.loc["single", "volatility"])
    assert list(result.loc[["calm", "wild", "single"], "n_returns"]) == [3, 2, 1]


# ---------- max drawdown ----------


def series(values, start="2024-01-01"):
    dates = pd.date_range(start, periods=len(values), freq="D")
    return pd.Series(values, index=dates, dtype=float)


def test_known_drawdown_with_recovery():
    # peak 120 on day 2, trough 90 on day 3: 90 / 120 - 1 = -25 %, back above 120 on day 5
    s = series([100, 120, 90, 110, 130])
    result = max_drawdown(s)
    assert result["max_drawdown"] == pytest.approx(-0.25)
    assert result["peak_date"] == pd.Timestamp("2024-01-02")
    assert result["trough_date"] == pd.Timestamp("2024-01-03")
    assert result["recovery_date"] == pd.Timestamp("2024-01-05")


def test_largest_of_several_drawdowns_wins():
    # first fall 100 -> 95 (-5 %), second 110 -> 77 (-30 %)
    s = series([100, 95, 110, 77, 80])
    result = max_drawdown(s)
    assert result["max_drawdown"] == pytest.approx(-0.30)
    assert result["peak_date"] == pd.Timestamp("2024-01-03")


def test_not_recovered_gives_nat():
    result = max_drawdown(series([100, 80, 90]))
    assert result["max_drawdown"] == pytest.approx(-0.20)
    assert pd.isna(result["recovery_date"])


def test_rising_prices_have_zero_drawdown():
    result = max_drawdown(series([100, 101, 102, 103]))
    assert result["max_drawdown"] == 0
    assert pd.isna(result["trough_date"])


def test_empty_series_gives_nan():
    assert math.isnan(max_drawdown(pd.Series(dtype=float))["max_drawdown"])


def test_drawdown_by_fund_keeps_funds_apart():
    prices = pd.DataFrame(
        {
            "fund_id": ["a", "a", "a", "b", "b"],
            "date": pd.to_datetime(
                ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-01", "2024-01-02"]
            ),
            "value": [100.0, 50.0, 60.0, 10.0, 11.0],
        }
    )
    result = drawdown_by_fund(prices).set_index("fund_id")
    assert result.loc["a", "max_drawdown"] == pytest.approx(-0.50)
    assert result.loc["b", "max_drawdown"] == 0


# ---------- historical VaR ----------


def test_var_picks_known_return_from_twenty():
    # 20 returns: -10 %, -9 %, ..., +9 % (in steps of 1 %).
    # 5 % of 20 = 1 observation in the tail; position (n - 1) * 0.05 = 0.95,
    # "lower" rounds down to position 0 -> the worst month, -10 %.
    returns = pd.Series([i / 100 for i in range(-10, 10)])
    assert historical_var(returns) == pytest.approx(-0.10)


def test_var_on_hundred_returns():
    # 100 returns: -50 %, -49 %, ..., +49 %. Position 99 * 0.05 = 4.95 -> 4,
    # the 5th worst month, -46 %.
    returns = pd.Series([i / 100 for i in range(-50, 50)])
    assert historical_var(returns) == pytest.approx(-0.46)


def test_var_does_not_depend_on_order():
    returns = pd.Series([i / 100 for i in range(-50, 50)])
    shuffled = returns.sample(frac=1, random_state=0)
    assert historical_var(shuffled) == historical_var(returns)


def test_var_is_an_observed_return():
    returns = pd.Series([0.013, -0.071, 0.002, -0.029, 0.044] * 5)
    assert historical_var(returns) in set(returns)


def test_var_at_99_is_at_least_as_bad_as_at_95():
    returns = pd.Series([i / 100 for i in range(-50, 50)])
    assert historical_var(returns, level=0.99) <= historical_var(returns, level=0.95)


def test_var_with_too_few_returns_is_nan():
    returns = pd.Series([0.01] * 19)
    assert math.isnan(historical_var(returns))
    assert not math.isnan(historical_var(returns, min_returns=10))


def test_var_by_fund_keeps_funds_apart():
    monthly = pd.DataFrame(
        {
            "fund_id": ["a"] * 20 + ["b"] * 20 + ["short"] * 5,
            "monthly_return": [i / 100 for i in range(-10, 10)]
            + [i / 1000 for i in range(-10, 10)]
            + [0.01] * 5,
        }
    )
    result = var_by_fund(monthly).set_index("fund_id")
    assert result.loc["a", "var"] == pytest.approx(-0.10)
    assert result.loc["b", "var"] == pytest.approx(-0.010)
    assert math.isnan(result.loc["short", "var"])
    assert result.loc["short", "n_returns"] == 5


# ---------- MRM class ----------


@pytest.mark.parametrize(
    "volatility, expected",
    [
        (0.0, 1),
        (0.0049, 1),
        (0.005, 2),  # lower bound belongs to the higher class
        (0.0499, 2),
        (0.05, 3),
        (0.1199, 3),
        (0.12, 4),
        (0.20, 5),
        (0.30, 6),
        (0.7999, 6),
        (0.80, 7),
        (1.50, 7),
    ],
)
def test_mrm_class_bands(volatility, expected):
    assert mrm_class(volatility) == expected


def test_mrm_class_nan():
    assert math.isnan(mrm_class(float("nan")))
