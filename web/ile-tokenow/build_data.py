"""Buduje dane strony „Ile tokenów zajmuje tekst w różnych językach” (index.html) z tabel w results/tables/.

Dane strony to stała `D` w index.html: lista 25 języków i 52 tokenizerów
z tokenami na słowo. Wszystko pochodzi z plików wynikowych repo:

  * results/tables/fertility_wide.csv  - tokeny na słowo (język × tokenizer),
  * results/tables/fertility_long.csv  - nazwy języków po polsku i angielsku,
  * results/tables/agg_tokenizers.csv  - kolejność, etykiety, grupa (z Polski), słownik.

    python web/ile-tokenow/build_data.py            # sprawdza zgodność (kod 1, gdy inne)
    python web/ile-tokenow/build_data.py --write    # wpisuje dane do index.html
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PAGE = Path(__file__).resolve().parent / "index.html"
TABLES = ROOT / "results" / "tables"
DATA_RE = re.compile(r"const D=(\{.*?\});let EN=false", re.S)


def build_data(tables: Path = TABLES) -> dict:
    """Zwraca dane strony (dict) złożone wyłącznie z tabel wynikowych."""
    wide = pd.read_csv(tables / "fertility_wide.csv").set_index("language")
    agg = pd.read_csv(tables / "agg_tokenizers.csv")
    names = (pd.read_csv(tables / "fertility_long.csv")
             .drop_duplicates("language")[["language", "language_pl", "language_en"]]
             .set_index("language"))

    missing_langs = [c for c in wide.index if c not in names.index]
    if missing_langs:
        raise SystemExit(f"brak nazw języków w fertility_long.csv: {missing_langs}")
    missing_toks = [t for t in agg["tokenizer"] if t not in wide.columns]
    if missing_toks:
        raise SystemExit(f"brak kolumn tokenizerów w fertility_wide.csv: {missing_toks}")

    codes = sorted(wide.index, key=lambda c: names.loc[c, "language_pl"])
    langs = [[c, names.loc[c, "language_pl"], names.loc[c, "language_en"]] for c in codes]

    tok = []
    for row in agg.itertuples():
        vocab = 0 if pd.isna(row.vocab_size) else int(row.vocab_size)
        vals = [round(float(wide.loc[c, row.tokenizer]), 3) for c in codes]
        tok.append([row.label, 1 if row.group == "pl" else 0, vocab, vals])
    return {"langs": langs, "tok": tok}


def dumps(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true", help="wpisz dane do index.html")
    ap.add_argument("--check", action="store_true", help="tylko sprawdź zgodność (domyślnie)")
    args = ap.parse_args()

    html = PAGE.read_text(encoding="utf-8")
    match = DATA_RE.search(html)
    if not match:
        raise SystemExit("nie znaleziono danych `const D=...;let EN=false` w index.html")
    new = dumps(build_data())
    if args.write:
        PAGE.write_text(DATA_RE.sub(lambda _: "const D=" + new + ";let EN=false", html, count=1),
                        encoding="utf-8")
        print(f"zapisano dane ({len(new)} znaków) w {PAGE.relative_to(ROOT)}")
        return 0
    if match.group(1) != new:
        print("DANE NIEZGODNE z results/tables - uruchom: python web/ile-tokenow/build_data.py --write",
              file=sys.stderr)
        return 1
    print("OK: dane strony zgodne z results/tables")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
