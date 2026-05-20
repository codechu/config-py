"""Field-level validation: types, choices, range, required."""

from __future__ import annotations

import pytest

from codechu_config import Field, ValidationError


class TestTypeCoercion:
    def test_str_passes(self):
        assert Field(str).validate("hi") == "hi"

    def test_str_rejects_int(self):
        with pytest.raises(ValidationError):
            Field(str).validate(42)

    def test_int_from_int(self):
        assert Field(int).validate(5) == 5

    def test_int_from_str(self):
        assert Field(int).validate("5") == 5

    def test_int_from_float(self):
        assert Field(int).validate(5.0) == 5

    def test_int_rejects_bool(self):
        # bool-as-int is a footgun; reject explicitly.
        with pytest.raises(ValidationError):
            Field(int).validate(True)

    def test_float_from_int(self):
        assert Field(float).validate(3) == 3.0

    def test_float_from_str(self):
        assert Field(float).validate("3.14") == pytest.approx(3.14)

    def test_bool_true(self):
        assert Field(bool).validate(True) is True

    def test_bool_from_str_yes(self):
        assert Field(bool).validate("yes") is True

    def test_bool_from_str_off(self):
        assert Field(bool).validate("off") is False

    def test_bool_from_bad_str(self):
        with pytest.raises(ValidationError):
            Field(bool).validate("maybe")

    def test_list_passes(self):
        assert Field(list).validate([1, 2]) == [1, 2]

    def test_list_from_tuple(self):
        assert Field(list).validate((1, 2)) == [1, 2]

    def test_dict_passes(self):
        assert Field(dict).validate({"a": 1}) == {"a": 1}

    def test_no_type_accepts_anything(self):
        assert Field().validate(object) is object


class TestChoices:
    def test_choice_in(self):
        assert Field(str, choices=["en", "tr"]).validate("tr") == "tr"

    def test_choice_out(self):
        with pytest.raises(ValidationError):
            Field(str, choices=["en", "tr"]).validate("de")


class TestRange:
    def test_within(self):
        assert Field(int, range=(0, 100)).validate(50) == 50

    def test_below(self):
        with pytest.raises(ValidationError):
            Field(int, range=(0, 100)).validate(-1)

    def test_above(self):
        with pytest.raises(ValidationError):
            Field(int, range=(0, 100)).validate(101)

    def test_inclusive_bounds(self):
        f = Field(float, range=(0.0, 1.0))
        assert f.validate(0.0) == 0.0
        assert f.validate(1.0) == 1.0
