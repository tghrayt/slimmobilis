"""Télécharge DVF géolocalisé pour la Métropole de Lyon.

Écrit un manifeste (URL, date, taille, SHA-256) pour rendre l'exploration reproductible.
Un fichier déjà présent n'est pas téléchargé de nouveau.
"""

import hashlib
import json
import ssl
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import certifi

BASE_URL = "https://files.data.gouv.fr/geo-dvf/latest/csv"
YEARS = range(2021, 2026)
ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
MANIFEST = ROOT / "dvf_manifest.json"
# Certificats de certifi : le magasin Windows peut contenir une racine expirée.
TLS_CONTEXT = ssl.create_default_context(cafile=certifi.where())


def load_municipality_codes() -> list[str]:
    config = json.loads((ROOT / "perimetre_lyon.json").read_text(encoding="utf-8"))
    return sorted(config["codes_dvf"])


def fetch(year: int, code: str) -> dict:
    url = f"{BASE_URL}/{year}/communes/69/{code}.csv"
    target = RAW_DIR / str(year) / f"{code}.csv"
    entry = {"annee": year, "code": code, "url": url}
    if not target.exists():
        try:
            with urllib.request.urlopen(url, timeout=30, context=TLS_CONTEXT) as response:
                content = response.read()
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return entry | {"statut": "absent"}
            raise
        target.parent.mkdir(parents=True, exist_ok=True)
        partial = target.with_suffix(".part")
        partial.write_bytes(content)
        partial.replace(target)
    content = target.read_bytes()
    fetched_at = datetime.fromtimestamp(target.stat().st_mtime, timezone.utc)
    return entry | {
        "statut": "ok",
        "recupere_le": fetched_at.isoformat(timespec="seconds"),
        "octets": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
    }


def main() -> None:
    jobs = [(year, code) for year in YEARS for code in load_municipality_codes()]
    with ThreadPoolExecutor(max_workers=6) as pool:
        entries = list(pool.map(lambda job: fetch(*job), jobs))
    MANIFEST.write_text(
        json.dumps(entries, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    present = [e for e in entries if e["statut"] == "ok"]
    print(f"{len(present)} fichiers, {sum(e['octets'] for e in present) / 1e6:.1f} Mo")
    for entry in entries:
        if entry["statut"] == "absent":
            print(f"absent : {entry['annee']}/{entry['code']}")


if __name__ == "__main__":
    main()
