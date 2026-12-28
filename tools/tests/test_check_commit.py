import pytest

from check_commit import MAX_BYTES, problems


@pytest.mark.parametrize(
    "path",
    [
        "exploration/data/raw/2024/69383.csv",
        "engine/model/estimator.txt",
        "engine/models/2025.2/low.bin",
        "engine/sales.parquet",
        "cache.pkl",
        ".env",
        "deploy/.env.local",
        "certs/dev.pfx",
    ],
)
def test_sensitive_files_are_refused(path):
    assert problems(path, b"contenu")


@pytest.mark.parametrize(
    "path",
    [
        "README.md",
        "deploy/.env.example",
        "exploration/models.py",
        "contracts/examples/house.json",
        "web/src/app/models/estimate.ts",
    ],
)
def test_ordinary_files_are_accepted(path):
    assert problems(path, b"contenu") == []


def test_dvf_content_is_refused_wherever_it_is():
    header = b"id_mutation" + b",date_mutation,valeur_fonciere\n"

    assert problems("notes.csv", header)


def test_large_files_are_refused():
    assert problems("image.png", b"0" * (MAX_BYTES + 1))
