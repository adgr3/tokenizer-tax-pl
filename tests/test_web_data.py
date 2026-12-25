"""Test zgodności strony web/ile-tokenow/index.html z plikami wynikowymi repo.

Każda liczba ze strony (tokeny na słowo, słownik, „z Polski”) jest porównywana
z results/tables, niezależnie od web/ile-tokenow/build_data.py.

    python tests/test_web_data.py

Kończy się „TEST OK” i kodem 0 albo listą niezgodności i kodem 1.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "web" / "ile-tokenow" / "index.html"
TABLES = ROOT / "results" / "tables"


def fail(msg: str) -> None:
    print("BŁĄD: " + msg)
    sys.exit(1)


def main() -> None:
    html = PAGE.read_text(encoding="utf-8")
    m = re.search(r"const D=(\{.*?\});let EN=false", html, re.S)
    if not m:
        fail("brak danych `const D=...` w index.html")
    page = json.loads(m.group(1))

    agg = pd.read_csv(TABLES / "agg_tokenizers.csv")
    long = pd.read_csv(TABLES / "fertility_long.csv")

    # --- języki: dokładnie te z tabel, posortowane po nazwie polskiej ---
    names = long.drop_duplicates("language")[["language", "language_pl", "language_en"]]
    names = names[names.language.isin(long.language)].set_index("language")
    expected_langs = [[c, r.language_pl, r.language_en]
                      for c, r in names.sort_values("language_pl").iterrows()]
    if page["langs"] != expected_langs:
        fail(f"lista języków inna niż w tabelach ({len(page['langs'])} vs {len(expected_langs)})")
    codes = [l[0] for l in page["langs"]]

    # --- tokenizery: kolejność i etykiety jak w agg_tokenizers.csv ---
    if [t[0] for t in page["tok"]] != list(agg["label"]):
        fail("kolejność/etykiety tokenizerów inne niż w agg_tokenizers.csv")
    if agg["label"].duplicated().any():
        fail("zduplikowane etykiety w agg_tokenizers.csv")

    # --- każda liczba: tokeny na słowo z fertility_long.csv ---
    src = long.set_index(["tokenizer", "language"])["fertility"]
    bad, checked = [], 0
    for tid, row in zip(agg["tokenizer"], agg.itertuples()):
        entry = next(t for t in page["tok"] if t[0] == row.label)
        if entry[1] != (1 if row.group == "pl" else 0):
            bad.append(f"{row.label}: „z Polski” {entry[1]} zamiast {int(row.group == 'pl')}")
        vocab = 0 if pd.isna(row.vocab_size) else int(row.vocab_size)
        if entry[2] != vocab:
            bad.append(f"{row.label}: słownik {entry[2]} zamiast {vocab}")
        for j, code in enumerate(codes):
            expected = round(float(src.loc[(tid, code)]), 3)
            checked += 1
            if entry[3][j] != expected:
                bad.append(f"{row.label} / {code}: {entry[3][j]} zamiast {expected}")

    if checked != len(agg) * len(codes):
        fail(f"sprawdzono {checked} liczb, oczekiwano {len(agg) * len(codes)}")
    if bad:
        print("\n".join(bad[:20]))
        fail(f"{len(bad)} niezgodności")
    print(f"TEST OK: {len(agg)} tokenizerów × {len(codes)} języków = {checked} liczb zgodnych z results/tables")


if __name__ == "__main__":
    main()
