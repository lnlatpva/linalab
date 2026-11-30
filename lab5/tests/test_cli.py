"""Интеграционные тесты CLI через subprocess."""

import subprocess
import sys
import json
import math
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent.parent
MAIN = ROOT / "main.py"

def run_cli(*args: str) -> subprocess.CompletedProcess:
    """Запустить main.py с аргументами."""

    return subprocess.run(
        [sys.executable, str(MAIN), *args],
        capture_output=True,
        text=True,
        cwd=ROOT,
        timeout=30,
    )

class TestCLI:

    def test_runs_successfully(self):
        r = run_cli(
            "--kind", "sine",
            "--n", "20",
            "--window", "3",
            "--seed", "1"
        )
        assert r.returncode == 0, r.stderr
        assert "Среднее" in r.stdout
        assert "SMA" in r.stdout

    def test_all_kinds_work(self):
        for kind in ("random", "sine", "trend"):
            r = run_cli("--kind", kind, "--n", "10")
            assert r.returncode == 0, f"{kind}: {r.stderr}"

    def test_defaults_work(self):
        r = run_cli()
        assert r.returncode == 0

    def test_invalid_kind_fails(self):
        r = run_cli("--kind", "foo")
        assert r.returncode != 0

    def test_invalid_n_fails_gracefully(self):
        r = run_cli("--n", "-5")
        assert r.returncode == 1
        assert "Ошибка" in r.stderr

    def test_benchmark_flag(self):
        r = run_cli(
            "--kind", "random",
            "--n", "50",
            "--window", "5",
            "--benchmark"
        )
        assert r.returncode == 0, r.stderr
        assert "list" in r.stdout
        assert "deque" in r.stdout

class TestCLIIO:

    def test_save_then_load(self, tmp_path):
        pytest.importorskip("num_series.io_json")
        path = tmp_path / "series.json"
        r1 = run_cli(
            "--kind", "sine",
            "--n", "10",
            "--save", str(path)
        )
        assert r1.returncode == 0, r1.stderr
        assert path.exists()
        r2 = run_cli(
            "--load", str(path),
            "--window", "3"
        )
        assert r2.returncode == 0, r2.stderr

    def test_load_missing_file_fails(self, tmp_path):
        pytest.importorskip("num_series.io_json")
        r = run_cli(
            "--load", str(tmp_path / "nope.json")
        )
        assert r.returncode == 1

# Индивидуальный вариант 13

class TestExponentialCLI:

    def test_exponential_series(self):
        r = run_cli(
            "--kind", "exponential",
            "--n", "100",
            "--seed", "42"
        )
        assert r.returncode == 0, r.stderr
        assert "exponential" in r.stdout
        assert "Асимметрия" in r.stdout
        assert "Эксцесс" in r.stdout

    def test_exponential_json_output(self):
        r = run_cli(
            "--kind", "exponential",
            "--n", "100",
            "--seed", "42",
            "--json"
        )
        assert r.returncode == 0, r.stderr
        result = json.loads(r.stdout)
        assert len(result["data"]) == 100
        assert all(
            x > 0 and math.isfinite(x)
            for x in result["data"]
        )
        assert math.isfinite(result["stats"]["skewness"])
        assert math.isfinite(result["stats"]["kurtosis"])

    @pytest.mark.parametrize("flag,value", [
        ("--n", "0"),
        ("--n", "-5"),
        ("--window", "0"),
        ("--window", "1001"),
        ("--alpha", "0"),
        ("--alpha", "1.5"),
    ])
    def test_invalid_flags(self, flag, value):
        r = run_cli(
            "--kind", "exponential",
            flag, value
        )
        assert r.returncode == 1
        assert "Ошибка" in r.stderr

    def test_unknown_flag(self):
        r = run_cli(
            "--kind", "exponential",
            "--unknown"
        )
        assert r.returncode == 2

class TestVariant13Additional:

    def test_sma_list_and_deque(self):

        r = run_cli(
            "--kind", "exponential",
            "--n", "2000",
            "--window", "10",
            "--seed", "42",
            "--json"
        )

        assert r.returncode == 0, r.stderr
        result = json.loads(r.stdout)
        assert len(result["data"]) == 2000
        assert len(result["sma"]) == 1991
        assert len(result["ema"]) == 2000
        assert result["sma_deque"] == pytest.approx(
            result["sma"]
        )
        assert all(
            x > 0 and math.isfinite(x)
            for x in result["data"]
        )
        assert all(
            math.isfinite(x)
            for x in result["stats"].values()
        )

    def test_json_with_benchmark(self):

        r = run_cli(
            "--kind", "exponential",
            "--n", "100",
            "--window", "10",
            "--json",
            "--benchmark"
        )
        assert r.returncode == 0, r.stderr
        result = json.loads(r.stdout)
        assert "benchmark" in result
        assert result["benchmark"]["list"] >= 0
        assert result["benchmark"]["deque"] >= 0

    def test_csv_export_and_load(self, tmp_path):

        path = tmp_path / "series.csv"
        r1 = run_cli(
            "--kind", "exponential",
            "--n", "20",
            "--window", "3",
            "--seed", "42",
            "--export", str(path),
            "--json"
        )
        assert r1.returncode == 0, r1.stderr
        r2 = run_cli(
            "--load", str(path),
            "--window", "3",
            "--json"
        )
        assert r2.returncode == 0, r2.stderr
        original = json.loads(r1.stdout)
        loaded = json.loads(r2.stdout)
        assert original["data"] == loaded["data"]

    def test_default_parameters(self):

        r = run_cli("--json")
        assert r.returncode == 0, r.stderr
        result = json.loads(r.stdout)
        assert len(result["data"]) == 1000
        assert len(result["sma"]) == 991