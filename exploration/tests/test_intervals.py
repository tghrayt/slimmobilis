import numpy as np
import pandas as pd
import pytest

from intervals import apply_margin, calibrate_margin, coverage

RNG = np.random.default_rng(0)


def test_calibration_reaches_the_requested_coverage_on_new_data():
    actual = pd.Series(RNG.normal(0, 1, 4000))
    kinds = pd.Series("Appartement", index=actual.index)
    low, high = pd.Series(-0.1, index=actual.index), pd.Series(0.1, index=actual.index)
    known, new = actual.index[:2000], actual.index[2000:]

    margin = calibrate_margin(actual[known], low[known], high[known], kinds[known], 0.8)
    new_low, new_high = apply_margin(low[new], high[new], kinds[new], margin)

    assert coverage(actual[new], new_low, new_high) == pytest.approx(80, abs=3)


def test_an_interval_that_is_too_wide_is_narrowed():
    actual = pd.Series(RNG.normal(0, 1, 2000))
    kinds = pd.Series("Maison", index=actual.index)

    margin = calibrate_margin(actual, actual * 0 - 5, actual * 0 + 5, kinds, 0.8)

    assert margin["Maison"] < 0


def test_each_property_type_has_its_own_margin():
    actual = pd.Series(np.r_[RNG.normal(0, 1, 1000), RNG.normal(0, 3, 1000)])
    kinds = pd.Series(["Appartement"] * 1000 + ["Maison"] * 1000)

    margin = calibrate_margin(actual, actual * 0, actual * 0, kinds, 0.8)

    assert margin["Maison"] > 2 * margin["Appartement"]


def test_bounds_never_cross():
    low, high = apply_margin(
        pd.Series([0.0]), pd.Series([0.1]), pd.Series(["Maison"]), pd.Series({"Maison": -1.0})
    )

    assert low.iloc[0] <= high.iloc[0]
