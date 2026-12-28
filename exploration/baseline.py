"""Baseline à battre : prix/m² médian du secteur, multiplié par la surface."""

import numpy as np
import pandas as pd


def between(sales: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    """Ventes de la période [start, end[."""
    return sales[(sales["date"] >= start) & (sales["date"] < end)]


def predict_price(
    history: pd.DataFrame, target: pd.DataFrame, sectors: list[str], min_sales: int = 1
) -> pd.Series:
    """Estime `target` avec les seules ventes de `history`.

    `sectors` va du plus fin au plus large. Un secteur ayant moins de `min_sales` ventes
    est ignoré au profit du suivant, puis de la médiane de toute la zone.
    """
    price_per_m2 = pd.Series(np.nan, index=target.index)
    for sector in sectors:
        stats = history.groupby([sector, "type_local"])["prix_m2"].agg(["median", "size"])
        medians = stats.loc[stats["size"] >= min_sales, "median"]
        keys = pd.MultiIndex.from_frame(target[[sector, "type_local"]])
        found = pd.Series(medians.reindex(keys).to_numpy(), index=target.index)
        price_per_m2 = price_per_m2.fillna(found)
    overall = history.groupby("type_local")["prix_m2"].median()
    price_per_m2 = price_per_m2.fillna(target["type_local"].map(overall))
    return price_per_m2 * target["surface"]


def evaluate(actual: pd.Series, predicted: pd.Series) -> dict[str, float]:
    error = (predicted - actual) / actual * 100
    return {
        "ventes": len(error),
        "erreur_mediane_pct": error.abs().median(),
        "a_10_pct": (error.abs() <= 10).mean() * 100,
        "a_20_pct": (error.abs() <= 20).mean() * 100,
        "biais_median_pct": error.median(),
    }
