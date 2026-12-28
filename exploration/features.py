"""Variables du modèle, calculées comme en production.

Une estimation n'utilise que les champs du contrat d'API (ADR 0007) et les ventes connues
à une date de coupure. L'entraînement reproduit cette situation semestre par semestre.
"""

from typing import NamedTuple

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

CONTRACT_COLUMNS = [
    "longitude", "latitude", "code_commune", "type_local", "surface", "pieces", "surface_terrain",
]
NEIGHBOURS = (5, 15, 50)
SIMILAR_NEIGHBOURS = 15
WEIGHTED_NEIGHBOURS = 60
BUILDING_METRES, BLOCK_METRES = 30, 150
AREA_BANDS = 12
HISTORY_MONTHS = 36
LEVEL_MONTHS = 6
# Une surface 10 % différente « éloigne » un voisin d'autant que 100 mètres.
METRES_PER_LOG_AREA = 1_000


class FeatureSet(NamedTuple):
    features: pd.DataFrame
    level: pd.Series  # prix/m² médian récent du type, dénominateur de la cible


class TrainingSet(NamedTuple):
    features: pd.DataFrame
    target: pd.Series
    level: pd.Series


def _to_metres(frame: pd.DataFrame) -> np.ndarray:
    # Projection locale : suffisante à l'échelle d'une métropole.
    x = (frame["longitude"] - 4.85) * 111_320 * np.cos(np.radians(45.75))
    y = (frame["latitude"] - 45.75) * 110_574
    return np.column_stack([x, y])


def _neighbour_median(tree: cKDTree, prices: np.ndarray, points: np.ndarray, k: int):
    k = min(k, len(prices))
    distances, indices = tree.query(points, k=k)
    distances, indices = distances.reshape(-1, k), indices.reshape(-1, k)
    return np.median(prices[indices], axis=1), distances[:, -1]


def _area_adjusted(prices: np.ndarray, areas: pd.Series) -> np.ndarray:
    """Logarithme du prix relatif, corrigé de l'effet habituel de la surface."""
    bands = pd.qcut(areas, AREA_BANDS, labels=False, duplicates="drop")
    series = pd.Series(prices, index=areas.index)
    return np.log(series / series.groupby(bands).transform("median")).to_numpy()


def _weighted_neighbours(tree: cKDTree, values: np.ndarray, points: np.ndarray, scale: float):
    """Moyenne pondérée des voisins : un voisin à `scale` mètres pèse 1/e. Et poids total."""
    k = min(WEIGHTED_NEIGHBOURS, len(values))
    distances, indices = tree.query(points, k=k)
    distances, indices = distances.reshape(-1, k), indices.reshape(-1, k)
    weights = np.exp(-distances / scale) + 1e-9
    total = weights.sum(axis=1)
    return (values[indices] * weights).sum(axis=1) / total, total


def build_features(history: pd.DataFrame, target: pd.DataFrame, cutoff) -> FeatureSet:
    cutoff = pd.Timestamp(cutoff)
    if (history["date"] >= cutoff).any():
        raise ValueError("L'historique contient une vente postérieure à la date de coupure")

    history = history[history["date"] >= cutoff - pd.DateOffset(months=HISTORY_MONTHS)]
    recent = history[history["date"] >= cutoff - pd.DateOffset(months=LEVEL_MONTHS)]
    level = target["type_local"].map(recent.groupby("type_local")["prix_m2"].median())

    # Prix relatif au marché de son trimestre : neutralise la hausse ou la baisse générale.
    quarter = history["date"].dt.to_period("Q")
    market = history.groupby([quarter, "type_local"])["prix_m2"].transform("median")
    relative = history["prix_m2"] / market

    features = pd.DataFrame(index=target.index)
    position = _to_metres(target)
    features["x"], features["y"] = position[:, 0], position[:, 1]
    features["maison"] = (target["type_local"] == "Maison").astype(int)
    features["surface"] = target["surface"].astype(float)
    features["pieces"] = target["pieces"].astype(float)
    features["surface_par_piece"] = features["surface"] / features["pieces"]
    features["terrain"] = target["surface_terrain"].astype(float)

    municipality = relative.groupby([history["code_commune"], history["type_local"]]).median()
    keys = pd.MultiIndex.from_frame(target[["code_commune", "type_local"]])
    features["commune"] = municipality.reindex(keys).to_numpy()

    local = [f"voisins_{k}" for k in NEIGHBOURS]
    weighted = ["immeuble", "immeuble_poids", "pate_maisons"]
    for column in [*local, "distance_15", "voisins_similaires", *weighted]:
        features[column] = np.nan
    for kind, rows in target.groupby("type_local").groups.items():
        same_type = history["type_local"] == kind
        prices = relative[same_type].to_numpy()
        if len(prices) == 0:
            continue
        known, wanted = history[same_type], target.loc[rows]
        known_position, wanted_position = _to_metres(known), _to_metres(wanted)
        tree = cKDTree(known_position)
        for k in NEIGHBOURS:
            median, distance = _neighbour_median(tree, prices, wanted_position, k)
            features.loc[rows, f"voisins_{k}"] = median
            if k == 15:
                features.loc[rows, "distance_15"] = distance

        adjusted = _area_adjusted(prices, known["surface"])
        building, weight = _weighted_neighbours(tree, adjusted, wanted_position, BUILDING_METRES)
        features.loc[rows, "immeuble"] = building
        features.loc[rows, "immeuble_poids"] = weight
        features.loc[rows, "pate_maisons"], _ = _weighted_neighbours(
            tree, adjusted, wanted_position, BLOCK_METRES
        )

        def with_area(points, frame):
            return np.column_stack([points, np.log(frame["surface"]) * METRES_PER_LOG_AREA])

        similar_tree = cKDTree(with_area(known_position, known))
        features.loc[rows, "voisins_similaires"], _ = _neighbour_median(
            similar_tree, prices, with_area(wanted_position, wanted), SIMILAR_NEIGHBOURS
        )
    return FeatureSet(features, level)


def training_set(sales: pd.DataFrame, start: str, end: str) -> TrainingSet:
    """Variables et cible des ventes de [start, end[, calculées semestre par semestre.

    Les semestres sans historique sont ignorés. La cible est le logarithme du prix/m²
    rapporté au niveau du marché.
    """
    parts, levels = [], []
    cutoffs = pd.date_range(start, end, freq="6MS")
    for cutoff, following in zip(cutoffs[:-1], cutoffs[1:]):
        history = sales[sales["date"] < cutoff]
        semester = sales[(sales["date"] >= cutoff) & (sales["date"] < following)]
        if history.empty or semester.empty:
            continue
        result = build_features(history, semester, cutoff)
        parts.append(result.features)
        levels.append(result.level)
    features, level = pd.concat(parts), pd.concat(levels)
    target = np.log(sales.loc[features.index, "prix_m2"] / level)
    return TrainingSet(features, target, level)
