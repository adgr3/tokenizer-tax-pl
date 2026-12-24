"""Test generatora raportu: nie rusza tekstów ręcznych, a drugie uruchomienie nic nie zmienia.

    PYTHONUTF8=1 python tests/test_report_idempotent.py

Pracuje na kopii results/, charts/, publish/ i README.md w katalogu tymczasowym.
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


def check(ok: bool, msg: str) -> None:
    if not ok:
        print("BŁĄD: " + msg)
        sys.exit(1)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="tt_report_") as tmp:
        work = Path(tmp)
        for d in ("results", "charts", "publish", "report"):
            shutil.copytree(ROOT / d, work / d)
        readme = work / "README.md"
        original = (ROOT / "README.md").read_text(encoding="utf-8")
        readme.write_text(original + "\n" + MANUAL, encoding="utf-8")
        extra = work / "publish" / "bench_team" / "tokenizer-fertility" / "reczny.txt"
        extra.write_text("plik dodany ręcznie", encoding="utf-8")

        r = run(work)
        check(r.returncode == 0, r.stderr[-2000:])
        first = snapshot(work)
        text = readme.read_text(encoding="utf-8")
        check(text == original + "\n" + MANUAL,
              "README z repozytorium różni się od wyniku generatora (albo zniknął tekst ręczny)")
        check(extra.exists(), "generator skasował ręcznie dodany plik w publish/")
        for phrase in ("66 wpisów modeli językowych", "4 tokenizery enkoderów", "unikalne tokenizery LLM: 52",
                       "Przez OpenRouter nie zmierzono", "Data: 2026-11-01."):
            check(phrase in text, f"brak w README: {phrase}")

        r = run(work)
        check(r.returncode == 0, r.stderr[-2000:])
        second = snapshot(work)
        changed = sorted(k for k in first.keys() | second.keys() if first.get(k) != second.get(k))
        check(not changed, f"drugie uruchomienie zmieniło pliki: {changed}")

        readme.write_text("# README bez znaczników\n", encoding="utf-8")
        before = snapshot(work)
        r = run(work)
        check(r.returncode != 0, "bez znaczników generator powinien odmówić")
        check(snapshot(work) == before, "bez znaczników generator mimo to coś zapisał")

    print("TEST OK: teksty ręczne zostają, drugie uruchomienie nic nie zmienia, bez znaczników nic nie jest nadpisywane")


if __name__ == "__main__":
    main()
