"""Test generatora raportu: nie rusza tekstów ręcznych, a drugie uruchomienie nic nie zmienia.

    PYTHONUTF8=1 python tests/test_report_idempotent.py

Sprawdza README.md oraz pliki tekstowe w report/ i publish/.
Pracuje na kopii results/, charts/, publish/, report/ i README.md w katalogu tymczasowym.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANUAL = "## Sekcja dopisana ręcznie\n\nTego generator nie może skasować.\n"


def run(work: Path) -> subprocess.CompletedProcess:
    env = {**os.environ, "TT_WORKDIR": str(work), "PYTHONUTF8": "1"}
    return subprocess.run([sys.executable, "-m", "tt.report"], cwd=ROOT, env=env,
                          capture_output=True, text=True, encoding="utf-8")


def snapshot(work: Path) -> dict[str, bytes]:
    return {p.relative_to(work).as_posix(): p.read_bytes() for p in sorted(work.rglob("*")) if p.is_file()}


MARKED = ["README.md", "report/DISCORD.md", "publish/hf/README.md",
          "publish/bench_team/tokenizer-fertility/README.md",
          "publish/bench_team/tokenizer-fertility/RECIPE.md", "publish/nergal/KOMENTARZ.md"]
NOTE = "\nDopisek ręczny, który ma zostać.\n"
# pisany w całości ręcznie (bez znaczników): generator nie może go dotykać
HAND = "report/WNIOSKI.md"


def lf(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n")


def check(ok: bool, msg: str) -> None:
    if not ok:
        print("BŁĄD: " + msg)
        sys.exit(1)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="tt_report_") as tmp:
        work = Path(tmp)
        for d in ("results", "charts", "publish", "report"):
            shutil.copytree(ROOT / d, work / d)
        shutil.copy(ROOT / "README.md", work / "README.md")
        readme = work / "README.md"
        expected = {}
        for rel in MARKED:
            path = work / rel
            data = lf((ROOT / rel).read_bytes())
            expected[rel] = data + (MANUAL if rel == "README.md" else NOTE).encode("utf-8")
            path.write_bytes(expected[rel])
        hand = work / HAND
        hand_bytes = lf((ROOT / HAND).read_bytes()) + NOTE.encode("utf-8")
        hand.write_bytes(hand_bytes)
        extra = work / "publish" / "bench_team" / "tokenizer-fertility" / "reczny.txt"
        extra.write_text("plik dodany ręcznie", encoding="utf-8")

        r = run(work)
        check(r.returncode == 0, r.stderr[-2000:])
        first = snapshot(work)
        for rel in MARKED:
            check((work / rel).read_bytes() == expected[rel],
                  f"{rel} z repozytorium różni się od wyniku generatora (albo zniknął tekst ręczny)")
        check(hand.read_bytes() == hand_bytes, f"generator zmienił ręcznie pisany {HAND}")
        check(extra.exists(), "generator skasował ręcznie dodany plik w publish/")
        text = readme.read_text(encoding="utf-8")
        for phrase in ("66 wpisów modeli językowych", "4 tokenizery enkoderów", "unikalne tokenizery LLM: 52",
                       "Przez OpenRouter nie zmierzono", "Data: 2026-11-01.", "## Strona „Ile tokenów zajmuje"):
            check(phrase in text, f"brak w README: {phrase}")

        r = run(work)
        check(r.returncode == 0, r.stderr[-2000:])
        second = snapshot(work)
        changed = sorted(k for k in first.keys() | second.keys() if first.get(k) != second.get(k))
        check(not changed, f"drugie uruchomienie zmieniło pliki: {changed}")

        for rel in MARKED:
            path = work / rel
            keep = path.read_bytes()
            path.write_text("# plik bez znaczników\n", encoding="utf-8")
            before = snapshot(work)
            r = run(work)
            check(r.returncode != 0, f"{rel} bez znaczników: generator powinien odmówić")
            check(snapshot(work) == before, f"{rel} bez znaczników: generator mimo to coś zapisał")
            path.write_bytes(keep)

    print("TEST OK: teksty ręczne zostają, drugie uruchomienie nic nie zmienia, bez znaczników nic nie jest nadpisywane")


if __name__ == "__main__":
    main()
