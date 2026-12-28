import numpy as np
import pandas as pd
import pytest

from features import CONTRACT_COLUMNS, build_features, training_set


def make_sales(n=120, start="2023-01-01", price_per_m2=4000.0, kind="Appartement", seed=0):
    rng = np.random.default_rng(seed)
    surface = rng.uniform(30, 90, n)
    return pd.DataFrame(
        {
            "date": pd.date_range(start, periods=n, freq="D"),
            "code_commune": "69383",
            "type_local": kind,
            "surface": surface,
            "pieces": 3,
            "surface_terrain": np.nan,
            "longitude": 4.85 + rng.normal(0, 0.01, n),
            "latitude": 45.75 + rng.normal(0, 0.01, n),
            "prix": price_per_m2 * surface,
            "prix_m2": price_per_m2,
        }
    )


def both_types(**kwargs):
    return pd.concat(
        [make_sales(**kwargs), make_sales(kind="Maison", seed=1, **kwargs)], ignore_index=True
    )


def test_sales_on_or_after_the_cutoff_are_refused_as_history():
    history = both_types()

    with pytest.raises(ValueError, match="postérieure"):
        build_features(history, history.head(1), history["date"].max())


def test_only_fields_of_the_api_contract_are_read():
    history = both_types()
    target = history.head(5)

    complete = build_features(history, target, "2024-01-01").features
    minimal = build_features(history, target[CONTRACT_COLUMNS], "2024-01-01").features

    pd.testing.assert_frame_equal(complete, minimal)


def test_price_level_is_the_recent_median_of_the_type():
    history = pd.concat(
        [make_sales(price_per_m2=3000.0), make_sales(kind="Maison", price_per_m2=5000.0)],
        ignore_index=True,
    )
    target = history.iloc[[0, -1]]

    assert build_features(history, target, "2023-06-01").level.tolist() == [3000, 5000]


def test_neighbours_capture_a_local_price_difference():
    cheap = both_types(price_per_m2=2000.0)
    expensive = both_types(price_per_m2=6000.0)
    expensive["longitude"] += 0.2
    history = pd.concat([cheap, expensive], ignore_index=True)
    target = pd.concat([cheap.head(1), expensive.head(1)])

    neighbours = build_features(history, target, "2024-01-01").features["voisins_15"]

    assert neighbours.iloc[1] / neighbours.iloc[0] == pytest.approx(3)


def test_general_price_change_does_not_distort_neighbour_prices():
    old = both_types(start="2022-01-01", n=80, price_per_m2=5000.0)
    recent = both_types(start="2023-01-01", n=80, price_per_m2=4000.0)
    history = pd.concat([old, recent], ignore_index=True)

    features = build_features(history, recent.head(3), "2023-06-01").features

    assert features["voisins_50"].tolist() == pytest.approx([1, 1, 1])


def test_training_features_only_use_sales_before_each_semester():
    sales = pd.concat(
        [both_types(start="2022-01-01"), both_types(start="2022-08-01")], ignore_index=True
    )
    altered = sales.copy()
    is_second = altered["date"] >= "2022-07-01"
    altered.loc[is_second, "prix_m2"] *= 10

    original = training_set(sales, "2022-07-01", "2023-01-01")
    changed = training_set(altered, "2022-07-01", "2023-01-01")

    pd.testing.assert_frame_equal(original.features, changed.features)
    assert (changed.target > original.target).all()


def test_first_semester_without_history_is_skipped():
    sales = pd.concat(
        [both_types(start="2022-01-01"), both_types(start="2022-08-01")], ignore_index=True
    )

    result = training_set(sales, "2022-01-01", "2023-01-01")

    assert len(result.features) == (sales["date"] >= "2022-07-01").sum()


def test_same_building_sales_outweigh_the_wider_area():
    area = both_types(price_per_m2=4000.0)
    building = make_sales(n=5, start="2023-03-01", price_per_m2=8000.0, seed=3)
    building[["longitude", "latitude"]] = [4.80, 45.70]
    history = pd.concat([area, building], ignore_index=True)
    target = pd.concat([building.head(1), area.head(1)])

    features = build_features(history, target, "2024-01-01").features

    assert features["immeuble"].iloc[0] == pytest.approx(np.log(2), abs=0.05)
    assert features["immeuble"].iloc[1] == pytest.approx(0, abs=0.05)
    assert features["immeuble_poids"].iloc[0] == pytest.approx(5, abs=0.1)
