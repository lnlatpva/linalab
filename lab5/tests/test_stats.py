"""Тесты модуля num_series.stats."""

import math
import pytest
from num_series.stats import (
    mean,
    median,
    spread,
    summarize,
    skewness,
    kurtosis,
    check_exponential_series,
)

from num_series.generator import exponential_series

class TestMean:

    @pytest.mark.parametrize("data,expected", [
        ([1], 1.0),
        ([1, 2, 3], 2.0),
        ([1, 2, 3, 4], 2.5),
        ([-5, 5], 0.0),
        ([0, 0, 0], 0.0),
    ])
    def test_basic(self, data, expected):
        assert mean(data) == pytest.approx(expected)

    def test_empty_raises(self):
        with pytest.raises(ValueError, match="пуст"):
            mean([])

    def test_floats(self):
        assert mean([0.1, 0.2, 0.3]) == pytest.approx(0.2)

class TestMedian:

    @pytest.mark.parametrize("data,expected", [
        ([1], 1),
        ([1, 2, 3], 2),
        ([3, 1, 2], 2),
        ([1, 2, 3, 4], 2.5),
        ([4, 1, 3, 2], 2.5),
        ([-3, -1, -2], -2),
        ([0, 0, 0, 0], 0),
    ])
    def test_basic(self, data, expected):
        assert median(data) == pytest.approx(expected)

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            median([])

    def test_resistant_to_outlier(self):
        clean = [1, 2, 3, 4, 5]
        with_outlier = [1, 2, 3, 4, 1000]
        assert median(clean) == 3
        assert median(with_outlier) == 3

class TestSpread:

    @pytest.mark.parametrize("data,expected", [
        ([5], 0),
        ([1, 2, 3], 2),
        ([-10, 10], 20),
        ([0, 0, 0], 0),
    ])
    def test_basic(self, data, expected):
        assert spread(data) == expected

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            spread([])


class TestSummarize:

    def test_keys(self):
        s = summarize([1, 2, 3, 4, 5])
        assert set(s) == {
            "count", "mean", "median",
            "spread", "min", "max"
        }

    def test_values(self):
        s = summarize([1, 2, 3, 4, 5])
        assert s["count"] == 5
        assert s["mean"] == pytest.approx(3.0)
        assert s["median"] == 3
        assert s["spread"] == 4
        assert s["min"] == 1
        assert s["max"] == 5

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            summarize([])

# Индивидуальный вариант 13

class TestSkewness:

    @pytest.mark.parametrize("data,expected", [
        ([1, 2, 3], 0.0),
        ([1, 1, 4], 0.7071067811865476),
        ([1, 4, 4], -0.7071067811865476),
        ([5, 5, 5], 0.0),
    ])
    def test_basic(self, data, expected):
        assert skewness(data) == pytest.approx(expected)

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            skewness([])

    def test_finite_result(self):
        data = exponential_series(1000, seed=42)

        assert math.isfinite(skewness(data))

class TestKurtosis:

    @pytest.mark.parametrize("data,expected", [
        ([1, 2, 3], -1.5),
        ([1, 2], -2.0),
        ([1, 2, 3, 4], -1.36),
        ([5, 5, 5], 0.0),
    ])
    def test_basic(self, data, expected):
        assert kurtosis(data) == pytest.approx(expected)

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            kurtosis([])

    def test_finite_result(self):
        data = exponential_series(1000, seed=42)

        assert math.isfinite(kurtosis(data))

class TestExponentialSeriesEdgeCase:

    def test_valid_series(self):
        data = exponential_series(1000, seed=42)
        assert check_exponential_series(data) is True

    @pytest.mark.parametrize("data", [
        [0, 1, 2],
        [-1, 1, 2],
        [1, float("nan"), 2],
        [1, float("inf"), 2],
        [1, float("-inf"), 2],
    ])
    def test_invalid_values(self, data):
        assert check_exponential_series(data) is False

    def test_single_element(self):
        assert check_exponential_series([1.0]) is True

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            check_exponential_series([])