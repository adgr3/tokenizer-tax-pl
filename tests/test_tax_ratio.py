"""Test opisu „podatku” polskiego względem angielskiego w README i generatorze raportu.

Pilnuje, żeby 1,72× (średnia ilorazów po 52 tokenizerach) nie było mylone
z ilorazem średnich 2,44/1,57 = 1,55.

    PYTHONUTF8=1 python tests/test_tax_ratio.py

Kończy się „TEST OK” i kodem 0 albo komunikatem o błędzie i kodem 1.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tt.report import tax_vs_en_note  # noqa: E402

TABLES = ROOT / "results" / "tables"


def fail(msg: str) -> None:
    print("BŁĄD: " + msg)
    sys.exit(1)


def main() -> None:
    agg = pd.read_csv(TABLES / "agg_languages.csv", index_col=0)
    long = pd.read_csv(TABLES / "fertility_long.csv")
    tok = pd.read_csv(TABLES / "agg_tokenizers.csv")
    pl, en = agg.loc["pol_Latn"], agg.loc["eng_Latn"]

    wide = long.pivot_table(index="tokenizer", columns="language", values="fertility")
    ratios = (wide["pol_Latn"] / wide["eng_Latn"]).dropna()
    ratios = ratios[ratios.index.isin(tok["tokenizer"])]  # 52 unikalne tokenizery LLM
    mean_of_ratios = ratios.mean()
    ratio_of_means = pl["mean"] / en["mean"]

    if len(ratios) != 52:
        fail(f"ilorazów policzono {len(ratios)}, oczekiwano 52 unikalnych tokenizerów LLM")

    if abs(mean_of_ratios - pl["tax_vs_en_mean"]) > 1e-9:
        fail(f"tax_vs_en_mean={pl['tax_vs_en_mean']} != średnia ilorazów {mean_of_ratios}")
    if round(ratio_of_means, 2) != 1.55:
        fail(f"iloraz średnich {ratio_of_means} nie zaokrągla się do 1,55")
    if abs(mean_of_ratios - ratio_of_means) < 0.1:
        fail("średnia ilorazów i iloraz średnich są zbyt blisko — test nie odróżni pomyłki")

    note = tax_vs_en_note(pl["mean"], en["mean"], len(ratios))
    if "1,55" not in note or "2,44/1,57" not in note:
        fail(f"nota generatora nie podaje obu miar: {note}")

    for path in [ROOT / "README.md", ROOT / "report" / "WNIOSKI.md", ROOT / "report" / "DISCORD.md"]:
        for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if "2,45" in line or "1,58 tokenu" in line:
                fail(f"{path.name}:{no} ma nieaktualne liczby: {line}")
            if ("1,72×" in line or "1.72×" in line) and not ("1,55" in line or "1.55" in line):
                fail(f"{path.name}:{no} podaje 1,72× bez wyjaśnienia ilorazu średnich (1,55): {line}")

    print(f"TEST OK: 1,72 = średnia {len(ratios)} ilorazów, iloraz średnich = {ratio_of_means:.3f} (1,55)")


if __name__ == "__main__":
    main()
