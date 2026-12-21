"""Lightweight smoke tests for mag-drive-pump."""

from __future__ import annotations

import ast
import csv
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def test_template_metadata_and_csvs_exist() -> None:
    assert (ROOT / "pyproject.toml").is_file()
    assert (ROOT / ".cadbuildr" / "template.yaml").is_file()
    for rel in ("bom/bom.csv", "requirements/requirements.csv"):
        csv_path = ROOT / rel
        assert csv_path.is_file(), f"missing {rel}"
        with csv_path.open(encoding="utf-8", newline="") as fh:
            header = next(csv.reader(fh), [])
        assert header, f"empty CSV header in {rel}"


def test_python_sources_parse() -> None:
    py_files = sorted((ROOT / "pump").rglob("*.py")) + [ROOT / "main.py", ROOT / "cutaway.py"]
    assert py_files
    for path in py_files:
        assert path.is_file(), f"missing {path.name}"
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def test_top_level_import() -> None:
    pytest.importorskip("cadbuildr.foundation")
    pytest.importorskip("cadbuildr.fluids")
    pytest.importorskip("cadbuildr.stdlib")
    pytest.importorskip("cadbuildr.robotics")
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    import pump

    for name in ("DC40", "MagDrivePump", "WetEnd"):
        assert hasattr(pump, name)
