"""Le contrat est valide, et ses schémas acceptent ou refusent les bons messages."""

from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator, FormatChecker
from openapi_spec_validator import validate

SPEC = yaml.safe_load(
    (Path(__file__).parents[1] / "estimator.v1.yaml").read_text(encoding="utf-8")
)
APARTMENT = {
    "property_type": "apartment",
    "longitude": 4.8357,
    "latitude": 45.7651,
    "municipality_code": "69382",
    "area_m2": 65,
    "main_rooms": 3,
}
HOUSE = APARTMENT | {"property_type": "house", "area_m2": 120, "main_rooms": 5, "land_area_m2": 400}


def is_valid(schema: str, message: dict) -> bool:
    root = {"$ref": f"#/components/schemas/{schema}", "components": SPEC["components"]}
    return Draft202012Validator(root, format_checker=FormatChecker()).is_valid(message)


def without(message: dict, field: str) -> dict:
    return {key: value for key, value in message.items() if key != field}


def test_the_document_is_valid_openapi():
    validate(SPEC)


@pytest.mark.parametrize(
    "message",
    [
        APARTMENT,
        HOUSE,
        HOUSE | {"land_area_m2": None},
        without(HOUSE, "land_area_m2"),
        APARTMENT | {"area_m2": 9},
        APARTMENT | {"area_m2": 300},
        HOUSE | {"area_m2": 500, "land_area_m2": 10_000},
    ],
)
def test_accepted_requests(message):
    assert is_valid("EstimateRequest", message)


@pytest.mark.parametrize(
    "message",
    [
        APARTMENT | {"land_area_m2": 100},
        APARTMENT | {"area_m2": 8.9},
        APARTMENT | {"area_m2": 301},
        HOUSE | {"area_m2": 19},
        HOUSE | {"area_m2": 501},
        HOUSE | {"land_area_m2": 10_001},
        HOUSE | {"land_area_m2": 0},
        APARTMENT | {"main_rooms": 0},
        APARTMENT | {"main_rooms": 21},
        APARTMENT | {"main_rooms": 2.5},
        APARTMENT | {"property_type": "office"},
        APARTMENT | {"municipality_code": "75056"},
        APARTMENT | {"latitude": 48.85},
        APARTMENT | {"address": "12 rue Exemple"},
        without(APARTMENT, "longitude"),
    ],
)
def test_refused_requests(message):
    assert not is_valid("EstimateRequest", message)


def documented_examples() -> list:
    operation = SPEC["paths"]["/v1/estimates"]["post"]
    health = SPEC["paths"]["/health"]["get"]["responses"]
    found = []
    for body in [operation["requestBody"], *operation["responses"].values(), *health.values()]:
        if "$ref" in body:
            body = SPEC["components"]["responses"][body["$ref"].rsplit("/", 1)[1]]
        for media in body["content"].values():
            schema = media["schema"]["$ref"].rsplit("/", 1)[1]
            for name, example in media["examples"].items():
                found.append((schema, name, example["value"]))
    return found


@pytest.mark.parametrize("schema, name, example", documented_examples())
def test_every_documented_example_matches_its_schema(schema, name, example):
    assert is_valid(schema, example)


def test_an_estimate_explains_every_factor_family_once():
    estimate = next(value for schema, _, value in documented_examples() if schema == "Estimate")
    families = SPEC["components"]["schemas"]["Factor"]["properties"]["code"]["enum"]

    assert sorted(factor["code"] for factor in estimate["factors"]) == sorted(families)
    assert not is_valid("Estimate", estimate | {"factors": estimate["factors"][:3]})


def test_new_response_fields_are_a_compatible_change():
    estimate = next(value for schema, _, value in documented_examples() if schema == "Estimate")

    assert is_valid("Estimate", estimate | {"new_field": 1})
