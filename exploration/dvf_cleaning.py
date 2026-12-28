"""Nettoyage de DVF géolocalisé : d'un ensemble de lignes à une vente par logement.

Le prix DVF est celui de la mutation entière, répété sur chaque ligne. On ne garde donc
que les mutations portant sur un seul logement, avec ses dépendances éventuelles.
"""

from pathlib import Path
from typing import NamedTuple

import pandas as pd

DWELLINGS = ("Appartement", "Maison")
OUTBUILDING = "Dépendance"
BUSINESS_PREFIX = "Local industriel"
CARREZ_COLUMNS = [f"lot{i}_surface_carrez" for i in range(1, 6)]
LAND_USE = ["nature_culture", "nature_culture_speciale"]

# Bornes larges, en €/m², fixées sur les ventes antérieures au 2025-07-01 (hors jeu de
# test) : elles écartent les ventes symboliques et les erreurs, pas les biens de luxe.
PRICE_PER_M2_BOUNDS = {"Appartement": (750, 13_000), "Maison": (750, 15_000)}


class CleaningResult(NamedTuple):
    sales: pd.DataFrame
    report: pd.DataFrame
    initial: int


def load_raw(raw_dir: Path) -> pd.DataFrame:
    text_columns = [
        "id_mutation", "code_commune", "id_parcelle", "type_local", "nature_mutation",
        *LAND_USE,
    ]
    numeric_columns = [
        "numero_disposition", "valeur_fonciere", "surface_reelle_bati",
        "nombre_pieces_principales", "surface_terrain", "longitude", "latitude",
        *CARREZ_COLUMNS,
    ]
    files = sorted(raw_dir.glob("*/*.csv"))
    if not files:
        raise FileNotFoundError(f"Aucun fichier DVF dans {raw_dir} : lancer download_dvf.py")
    return pd.concat(
        [
            pd.read_csv(
                file,
                usecols=[*text_columns, *numeric_columns, "date_mutation"],
                dtype=dict.fromkeys(text_columns, "str"),
                encoding="utf-8",
            )
            for file in files
        ],
        ignore_index=True,
    )


def _dwelling_count(dwellings: pd.DataFrame) -> pd.Series:
    """Nombre de logements par mutation.

    DVF répète un logement pour chaque nature de culture de sa parcelle. Le nombre réel
    sur une parcelle est donc le plus grand nombre de lignes pour une même culture.
    """
    keys = ["id_mutation", "id_parcelle"]
    per_land_use = dwellings.groupby([*keys, *LAND_USE], dropna=False).size()
    count = per_land_use.groupby(level=keys, dropna=False).max().groupby("id_mutation").sum()
    features = ["type_local", "surface_reelle_bati", "nombre_pieces_principales"]
    distinct = dwellings.drop_duplicates(["id_mutation", *features]).groupby("id_mutation").size()
    return pd.concat([count, distinct], axis=1).max(axis=1)


def _land_area(raw: pd.DataFrame) -> pd.Series:
    parcels = raw.dropna(subset=["surface_terrain"]).drop_duplicates(
        ["id_mutation", "id_parcelle", *LAND_USE, "surface_terrain"]
    )
    return parcels.groupby("id_mutation")["surface_terrain"].sum()


def _outbuilding_count(raw: pd.DataFrame) -> pd.Series:
    # Approximation : DVF ne fournit pas d'identifiant de local.
    outbuildings = raw[raw["type_local"] == OUTBUILDING]
    keys = ["id_mutation", "id_parcelle"]
    per_land_use = outbuildings.groupby([*keys, *LAND_USE], dropna=False).size()
    return per_land_use.groupby(level=keys, dropna=False).max().groupby("id_mutation").sum()


def _one_row_per_mutation(raw: pd.DataFrame) -> pd.DataFrame:
    is_dwelling = raw["type_local"].isin(DWELLINGS)
    is_business = raw["type_local"].str.startswith(BUSINESS_PREFIX, na=False)
    # La ligne du logement porte la parcelle et les coordonnées à retenir.
    ordered = raw.assign(_order=~is_dwelling).sort_values(
        ["id_mutation", "_order"], kind="stable"
    )
    table = ordered.drop_duplicates("id_mutation").set_index("id_mutation")
    ids = raw["id_mutation"]
    table["nb_dispositions"] = raw.groupby("id_mutation")["numero_disposition"].nunique()
    table["nb_locaux_activite"] = is_business.groupby(ids).sum()
    table["nb_logements"] = _dwelling_count(raw[is_dwelling])
    table["nb_dependances"] = _outbuilding_count(raw)
    table["surface_terrain"] = _land_area(raw)
    table["surface_carrez"] = table[CARREZ_COLUMNS].apply(pd.to_numeric).sum(axis=1, min_count=1)
    counts = ["nb_logements", "nb_dependances"]
    table[counts] = table[counts].fillna(0).astype(int)
    return table


def _price_is_plausible(table: pd.DataFrame) -> pd.Series:
    price_per_m2 = table["valeur_fonciere"] / table["surface_reelle_bati"]
    low = table["type_local"].map({k: v[0] for k, v in PRICE_PER_M2_BOUNDS.items()})
    high = table["type_local"].map({k: v[1] for k, v in PRICE_PER_M2_BOUNDS.items()})
    return price_per_m2.between(low, high)


RULES = {
    "nature_vente": lambda t: t["nature_mutation"] == "Vente",
    "une_seule_disposition": lambda t: t["nb_dispositions"] == 1,
    "sans_local_activite": lambda t: t["nb_locaux_activite"] == 0,
    "avec_logement": lambda t: t["nb_logements"] > 0,
    "un_seul_logement": lambda t: t["nb_logements"] == 1,
    "donnees_completes": lambda t: (
        (t["valeur_fonciere"] > 0)
        & (t["surface_reelle_bati"] > 0)
        & (t["nombre_pieces_principales"] > 0)
        & t["longitude"].notna()
        & t["latitude"].notna()
    ),
    "prix_m2_plausible": _price_is_plausible,
}


def clean_sales(raw: pd.DataFrame) -> CleaningResult:
    """Applique les règles dans l'ordre et compte les mutations écartées par chacune."""
    table = _one_row_per_mutation(raw)
    initial = len(table)
    steps = []
    for name, rule in RULES.items():
        kept = table[rule(table)]
        steps.append({"regle": name, "ecartees": len(table) - len(kept), "restantes": len(kept)})
        table = kept

    sales = pd.DataFrame(
        {
            "date": pd.to_datetime(table["date_mutation"]),
            "code_commune": table["code_commune"],
            # Commune (5) + préfixe (3) + section (2) de l'identifiant de parcelle.
            "section": table["id_parcelle"].str[:10],
            "type_local": table["type_local"],
            "surface": table["surface_reelle_bati"].astype(float),
            "surface_carrez": table["surface_carrez"].astype(float),
            "pieces": table["nombre_pieces_principales"].astype(int),
            "surface_terrain": table["surface_terrain"].where(table["type_local"] == "Maison"),
            "nb_dependances": table["nb_dependances"],
            "longitude": table["longitude"],
            "latitude": table["latitude"],
            "prix": table["valeur_fonciere"].astype(float),
        }
    )
    sales["prix_m2"] = sales["prix"] / sales["surface"]
    return CleaningResult(sales, pd.DataFrame(steps).set_index("regle"), initial)
