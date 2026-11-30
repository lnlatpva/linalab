"""Тесты модуля num_series.generator."""

import math
import pytest

from num_series.generator import (
    random_series,
    sine_series,
    trend_series,
    exponential_series,
    _validate_n,
)

class TestValidateN:

    @pytest.mark.parametrize("n", [1, 5, 100, 1000])
    def test_positive_int_passes(self, n):
        _validate_n(n)

    @pytest.mark.parametrize("n", [0, -1, -100])
    def test_zero_and_negative_rejected(self, n):
        with pytest.raises(ValueError, match="положительным целым"):
            _validate_n(n)

    @pytest.mark.parametrize("n", [3.5, -0.1, 1.0000001])
    def test_non_integer_float_rejected(self, n):
        with pytest.raises(ValueError, match="положительным целым"):
            _validate_n(n)

    @pytest.mark.parametrize("n", ["5", "abc", None, [5], {"n": 5}])
    def test_bad_types_rejected(self, n):
        with pytest.raises(ValueError, match="положительным целым"):
            _validate_n(n)

    def test_error_message_contains_repr_and_cause(self):
        with pytest.raises(ValueError) as exc_info:
            _validate_n("abc")
        msg = str(exc_info.value)
        assert "'abc'" in msg
        assert "причина" in msg

    def test_float_integral_passes(self):
        _validate_n(3.0)

class TestRandomSeries:

    def test_length(self):
        assert len(random_series(10, seed=1)) == 10

    def test_reproducible_with_seed(self):
        assert random_series(20, seed=42) == random_series(20, seed=42)

    def test_different_seeds_differ(self):
        assert random_series(20, seed=1) != random_series(20, seed=2)

    def test_within_bounds(self):
        data = random_series(100, low=-5, high=5, seed=0)

        assert all(-5 <= x <= 5 for x in data)

    def test_low_ge_high_raises(self):
        with pytest.raises(ValueError, match="low должно быть меньше high"):
            random_series(5, low=10, high=5)

    def test_invalid_n_raises(self):
        with pytest.raises(ValueError):
            random_series(0)

class TestSineSeries:

    def test_length(self):
        assert len(sine_series(30, seed=0)) == 30

    def test_reproducible(self):
        assert sine_series(30, noise=0.5, seed=7) == \
               sine_series(30, noise=0.5, seed=7)

    def test_zero_noise_is_deterministic_without_seed(self):
        a = sine_series(20, noise=0.0, seed=1)
        b = sine_series(20, noise=0.0, seed=999)
        assert a == b

    def test_amplitude_bounds_without_noise(self):
        data = sine_series(100, amplitude=2.0, noise=0.0)
        assert all(-2.0 - 1e-9 <= x <= 2.0 + 1e-9 for x in data)

class TestTrendSeries:

    def test_linear_without_noise(self):
        data = trend_series(5, start=0, step=2.0, noise=0.0)
        assert data == [0.0, 2.0, 4.0, 6.0, 8.0]

    def test_length(self):
        assert len(trend_series(15, seed=0)) == 15

    def test_reproducible(self):
        assert trend_series(10, noise=0.5, seed=3) == \
               trend_series(10, noise=0.5, seed=3)

# Индивидуальный вариант 13

class TestExponentialSeries:

    @pytest.mark.parametrize("n", [1, 10, 100, 1000])
    def test_length(self, n):
        assert len(exponential_series(n, seed=42)) == n

    def test_reproducible(self):
        assert exponential_series(100, seed=42) == \
               exponential_series(100, seed=42)

    def test_different_seeds(self):
        assert exponential_series(100, seed=1) != \
               exponential_series(100, seed=2)

    def test_element_types(self):
        data = exponential_series(100, seed=42)
        assert all(isinstance(x, float) for x in data)

    def test_positive_and_finite_values(self):
        data = exponential_series(1000, lambd=0.5, seed=42)
        assert all(x > 0 and math.isfinite(x) for x in data)

    @pytest.mark.parametrize(
        "bad_lambda",
        [0, -1, -0.5, float("inf"), float("nan")]
    )
    def test_invalid_lambda_raises(self, bad_lambda):
        with pytest.raises(ValueError, match="lambda"):
            exponential_series(10, lambd=bad_lambda)

    @pytest.mark.parametrize("n", [0, -1, 3.5])
    def test_invalid_n_raises(self, n):
        with pytest.raises(ValueError):
            exponential_series(n)

    @pytest.mark.parametrize("generator", [
        random_series,
        sine_series,
        trend_series,
        exponential_series,
    ])
    def test_integral_float_length(self, generator):
        result = generator(3.0)
        assert len(result) == 3