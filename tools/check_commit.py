"""Refuse un commit contenant des données DVF, un modèle ou un fichier volumineux.

Appelé par `.githooks/pre-commit`. La recherche de secrets est faite par detect-secrets.
"""

import re
import subprocess
import sys

MAX_BYTES = 2_000_000
FORBIDDEN_PATHS = re.compile(
    r"""(^|/)data/            # données brutes ou préparées
      | (^|/)\.env(?!\.example$)(\.|$)
      | \.(pkl|joblib|parquet|db|sqlite|pem|pfx|key)$
      | (^|/)models?/.*\.(txt|bin|cbm|zip)$  # modèles entraînés : ils embarquent des ventes
    """,
    re.VERBOSE | re.IGNORECASE,
)
DVF_HEADER = re.compile(rb"id_mutation[,;|\t]date_mutation")


def problems(path: str, content: bytes) -> list[str]:
    found = []
    if FORBIDDEN_PATHS.search(path):
        found.append("emplacement ou type de fichier interdit")
    if len(content) > MAX_BYTES:
        found.append(f"plus de {MAX_BYTES // 1_000_000} Mo")
    if DVF_HEADER.search(content):
        found.append("en-tête d'un fichier DVF")
    return found


def _git(*args: str) -> bytes:
    return subprocess.run(["git", *args], check=True, capture_output=True).stdout


def main() -> int:
    names = _git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z")
    refused = 0
    for path in filter(None, names.decode("utf-8").split("\0")):
        for problem in problems(path, _git("show", f":{path}")):
            print(f"Refusé : {path} ({problem})", file=sys.stderr)
            refused += 1
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())
