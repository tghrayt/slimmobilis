"""Calibration de la fourchette (prédiction conforme sur quantiles)."""

import numpy as np
import pandas as pd


def calibrate_margin(
    actual: pd.Series, low: pd.Series, high: pd.Series, kinds: pd.Series, target: float
) -> pd.Series:
    """Marge à ajouter de chaque côté, par type de bien, pour couvrir `target` des ventes.

    Une marge négative resserre une fourchette trop large.
    """
    score = np.maximum(low - actual, actual - high)

    def margin(values: pd.Series) -> float:
        rank = min(int(np.ceil((len(values) + 1) * target)), len(values))
        return np.sort(values.to_numpy())[rank - 1]

    return score.groupby(kinds).apply(margin)


def apply_margin(
    low: pd.Series, high: pd.Series, kinds: pd.Series, margin: pd.Series
) -> tuple[pd.Series, pd.Series]:
    offset = kinds.map(margin)
    new_low, new_high = low - offset, high + offset
    middle = (new_low + new_high) / 2
    crossed = new_low > new_high
    return new_low.mask(crossed, middle), new_high.mask(crossed, middle)


def coverage(actual: pd.Series, low: pd.Series, high: pd.Series) -> float:
    return ((actual >= low) & (actual <= high)).mean() * 100
