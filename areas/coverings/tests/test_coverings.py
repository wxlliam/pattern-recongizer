import subprocess, sys
from pathlib import Path
import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import check  # noqa: E402
from scope import schoenheim  # noqa: E402

FANO = ["1 2 4", "2 3 5", "3 4 6", "4 5 7", "5 6 1", "6 7 2", "7 1 3"]


def build():
    if not (HERE / "search").exists():
        subprocess.check_call(["gcc", "-O2", "-o", str(HERE / "search"), str(HERE / "search.c"), "-lm"])


def test_checker_accepts_fano():
    assert check.verify(7, 3, 2, FANO) == (7, "VALID")


def test_checker_rejects_broken():
    assert "uncovered" in check.verify(7, 3, 2, FANO[:-1])[1]
    assert "repeats" in check.verify(7, 3, 2, ["1 1 2"] + FANO[1:])[1]
    assert "outside" in check.verify(7, 3, 2, ["1 2 8"] + FANO[1:])[1]


def test_schoenheim():
    assert schoenheim(7, 3, 2) == 7 and schoenheim(9, 4, 3) == 25


@pytest.mark.parametrize("v,k,t,b", [(7, 3, 2, 7), (9, 4, 3, 25), (10, 4, 3, 30), (12, 6, 3, 22), (9, 3, 2, 12)])
def test_search_finds_known_sizes(v, k, t, b, tmp_path):
    build()
    out = tmp_path / "d.txt"
    r = subprocess.run([str(HERE / "search"), str(v), str(k), str(t), str(b), "1", "20", str(out)], capture_output=True)
    assert r.returncode == 0
    assert check.verify(v, k, t, out.read_text().splitlines())[1] == "VALID"


def test_search_deterministic(tmp_path):
    build()
    for n in "ab":
        subprocess.run([str(HERE / "search"), "9", "4", "3", "25", "7", "20", str(tmp_path / n)], capture_output=True)
    assert (tmp_path / "a").read_text() == (tmp_path / "b").read_text()
