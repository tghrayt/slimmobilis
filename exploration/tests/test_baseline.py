import pandas as pd
import pytest

from baseline import between, evaluate, predict_price


def sales(*rows) -> pd.DataFrame:
    columns = ["date", "code_commune", "section", "type_local", "surface", "prix"]
    frame = pd.DataFrame(rows, columns=columns)
    frame["date"] = pd.to_datetime(frame["date"])
    frame["prix_m2"] = frame["prix"] / frame["surface"]
    return frame


def apartment(price_per_m2, section="S1", commune="C1", date="2024-01-01", kind="Appartement"):
    return (date, commune, section, kind, 10.0, price_per_m2 * 10.0)


def test_price_is_the_sector_median_times_the_area():
    history = sales(apartment(1000), apartment(2000), apartment(9000))
    target = sales(("2025-01-01", "C1", "S1", "Appartement", 50.0, 1.0))

    assert predict_price(history, target, ["code_commune"]).tolist() == [100_000]


def test_property_types_are_not_mixed():
    history = sales(apartment(1000), apartment(5000, kind="Maison"))

    assert predict_price(history, sales(apartment(1)), ["code_commune"]).tolist() == [10_000]


def test_a_sector_with_too_few_sales_falls_back_to_the_wider_one():
    history = sales(
        apartment(1000, "S1"), apartment(1000, "S1"), apartment(3000, "S2"),
        apartment(1000, "S1"),
    )
    target = sales(apartment(1, "S1"), apartment(1, "S2"), apartment(1, "inconnue"))

    prices = predict_price(history, target, ["section", "code_commune"], min_sales=2)

    assert prices.tolist() == [10_000, 10_000, 10_000]


def test_an_unknown_municipality_falls_back_to_the_whole_area():
    history = sales(apartment(1000), apartment(3000, commune="C2"))
    target = sales(apartment(1, commune="C9"))

    assert predict_price(history, target, ["code_commune"]).tolist() == [20_000]


def test_period_excludes_its_end():
    frame = sales(apartment(1, date="2024-12-31"), apartment(1, date="2025-01-01"))

    assert len(between(frame, "2024-01-01", "2025-01-01")) == 1


def test_metrics():
    actual = pd.Series([100.0, 100.0, 100.0, 100.0])
    predicted = pd.Series([105.0, 85.0, 130.0, 100.0])

    result = evaluate(actual, predicted)

    assert result["ventes"] == 4
    assert result["erreur_mediane_pct"] == pytest.approx(10.0)
    assert result["a_10_pct"] == pytest.approx(50.0)
    assert result["a_20_pct"] == pytest.approx(75.0)
    assert result["biais_median_pct"] == pytest.approx(2.5)
