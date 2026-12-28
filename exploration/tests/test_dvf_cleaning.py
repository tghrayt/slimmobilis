"""Règles de nettoyage DVF (ADR 0005), exprimées sur des mutations minimales."""

import pandas as pd
import pytest

from dvf_cleaning import PRICE_PER_M2_BOUNDS, clean_sales


def line(**overrides) -> dict:
    """Une ligne DVF : la vente simple d'un appartement, sauf indication contraire."""
    return {
        "id_mutation": "m1",
        "date_mutation": "2023-05-10",
        "numero_disposition": 1,
        "nature_mutation": "Vente",
        "valeur_fonciere": 250_000.0,
        "code_commune": "69383",
        "id_parcelle": "69383000AA0001",
        "type_local": "Appartement",
        "surface_reelle_bati": 50.0,
        "nombre_pieces_principales": 2.0,
        "nature_culture": None,
        "nature_culture_speciale": None,
        "surface_terrain": None,
        "lot1_surface_carrez": None,
        "lot2_surface_carrez": None,
        "lot3_surface_carrez": None,
        "lot4_surface_carrez": None,
        "lot5_surface_carrez": None,
        "longitude": 4.85,
        "latitude": 45.75,
    } | overrides


def house(**overrides) -> dict:
    defaults = {
        "type_local": "Maison",
        "surface_reelle_bati": 100.0,
        "nombre_pieces_principales": 5.0,
        "valeur_fonciere": 500_000.0,
        "nature_culture": "sols",
        "surface_terrain": 300.0,
    }
    return line(**(defaults | overrides))


def clean(*lines: dict) -> pd.DataFrame:
    return clean_sales(pd.DataFrame(lines)).sales


def rejected_by(*lines: dict) -> str:
    """Nom de l'unique règle qui a écarté une mutation."""
    report = clean_sales(pd.DataFrame(lines)).report
    rules = report[report["ecartees"] > 0].index.tolist()
    assert len(rules) == 1, rules
    return rules[0]


def test_a_simple_apartment_sale_is_kept():
    sale = clean(line()).iloc[0]

    assert sale["type_local"] == "Appartement"
    assert sale["prix"] == 250_000
    assert sale["surface"] == 50
    assert sale["prix_m2"] == 5_000


def test_outbuildings_are_grouped_with_the_dwelling():
    cellar = line(type_local="Dépendance", surface_reelle_bati=None, nombre_pieces_principales=0)

    sales = clean(line(), cellar)

    assert len(sales) == 1
    assert sales.iloc[0]["nb_dependances"] == 1
    assert sales.iloc[0]["prix"] == 250_000


def test_a_house_repeated_for_each_land_type_is_one_house():
    sales = clean(house(), house(nature_culture="jardins", surface_terrain=200.0))

    assert len(sales) == 1
    assert sales.iloc[0]["surface"] == 100
    assert sales.iloc[0]["surface_terrain"] == 500


def test_land_repeated_for_an_outbuilding_is_counted_once():
    garage = house(type_local="Dépendance", surface_reelle_bati=None, nombre_pieces_principales=0)

    assert clean(house(), garage).iloc[0]["surface_terrain"] == 300


def test_land_on_an_unbuilt_parcel_is_added():
    garden = house(
        type_local=None,
        surface_reelle_bati=None,
        nombre_pieces_principales=None,
        id_parcelle="69383000AA0002",
        nature_culture="jardins",
        surface_terrain=150.0,
    )

    assert clean(house(), garden).iloc[0]["surface_terrain"] == 450


def test_an_apartment_has_no_land_area():
    sale = clean(line(nature_culture="sols", surface_terrain=800.0)).iloc[0]

    assert pd.isna(sale["surface_terrain"])


def test_carrez_area_is_the_sum_of_the_lots():
    sale = clean(line(lot1_surface_carrez=40.0, lot2_surface_carrez=8.5)).iloc[0]

    assert sale["surface_carrez"] == 48.5


def test_missing_carrez_area_stays_missing():
    assert pd.isna(clean(line()).iloc[0]["surface_carrez"])


def test_two_different_apartments_are_rejected():
    assert rejected_by(line(), line(surface_reelle_bati=70.0)) == "un_seul_logement"


def test_two_identical_apartments_are_not_mistaken_for_a_duplicate():
    assert rejected_by(line(), line()) == "un_seul_logement"


def test_identical_houses_on_two_parcels_are_rejected():
    assert rejected_by(house(), house(id_parcelle="69383000AA0002")) == "un_seul_logement"


def test_a_sale_without_dwelling_is_rejected():
    garage = line(type_local="Dépendance", surface_reelle_bati=None, nombre_pieces_principales=0)

    assert rejected_by(garage) == "avec_logement"


def test_a_sale_including_business_premises_is_rejected():
    shop = line(type_local="Local industriel. commercial ou assimilé")

    assert rejected_by(line(), shop) == "sans_local_activite"


@pytest.mark.parametrize(
    "nature", ["Vente en l'état futur d'achèvement", "Echange", "Adjudication", "Expropriation"]
)
def test_other_transfers_are_rejected(nature):
    assert rejected_by(line(nature_mutation=nature)) == "nature_vente"


def test_a_sale_with_several_dispositions_is_rejected():
    other = line(numero_disposition=2, type_local="Dépendance")

    assert rejected_by(line(), other) == "une_seule_disposition"


@pytest.mark.parametrize(
    "missing",
    [
        {"valeur_fonciere": None},
        {"surface_reelle_bati": None},
        {"surface_reelle_bati": 0.0},
        {"nombre_pieces_principales": 0.0},
        {"longitude": None},
    ],
)
def test_incomplete_sales_are_rejected(missing):
    assert rejected_by(line(**missing)) == "donnees_completes"


@pytest.mark.parametrize("type_local", ["Appartement", "Maison"])
def test_price_bounds_are_inclusive(type_local):
    low, high = PRICE_PER_M2_BOUNDS[type_local]

    def sale(price_per_m2):
        return line(type_local=type_local, valeur_fonciere=price_per_m2 * 50)

    assert len(clean(sale(low))) == 1
    assert len(clean(sale(high))) == 1
    assert rejected_by(sale(low - 1)) == "prix_m2_plausible"
    assert rejected_by(sale(high + 1)) == "prix_m2_plausible"


def test_report_accounts_for_every_mutation():
    result = clean_sales(
        pd.DataFrame(
            [
                line(),
                line(id_mutation="m2", nature_mutation="Echange"),
                line(id_mutation="m3", valeur_fonciere=1.0),
            ]
        )
    )

    assert result.initial == 3
    assert len(result.sales) == 1
    assert result.initial - result.report["ecartees"].sum() == len(result.sales)
    assert result.report["restantes"].iloc[-1] == len(result.sales)
