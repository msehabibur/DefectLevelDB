"""Unit tests of the four-model check (defectleveldb.compare)."""
import pytest

from defectleveldb import charge_key, count_disagreements, defect_key, in_database


@pytest.mark.parametrize("a, b", [("0/1+", "+1/0"), ("0/+1", "+1/0"), ("0/1-", "0/-1"), ("0/1−", "-1/0"), ("+2/0", "0/2+")])
def test_charge_key_ignores_order_and_writing(a, b):
    assert charge_key(a) == charge_key(b)


def test_charge_key_keeps_the_sign():
    assert charge_key("0/+1") != charge_key("0/-1")
    assert charge_key("+2/0") != charge_key("0/-2")


@pytest.mark.parametrize("pair", ["unstated", "", "0/"])
def test_charge_key_unstated_is_none(pair):
    assert charge_key(pair) is None


@pytest.mark.parametrize("name", ["V_I", "VI", "v i", " V_I "])
def test_defect_key_one_notation(name):
    assert defect_key(name) == "vi"


RECORD = {"defect_notation": "V_I", "level_ev": 0.38, "charge_transition": "+1/0"}


def level(energy=0.38, defect="V_I", pair="0/+1"):
    return {"energy_ev": energy, "defect": defect, "charge_pair": pair}


def test_four_agreeing_models_keep_the_level():
    n = count_disagreements(RECORD, {m: [level()] for m in "abcd"})
    assert n == {"energy": 0, "defect": 0, "charge": 0}
    assert in_database(n)


def test_energy_within_tolerance_matches():
    n = count_disagreements(RECORD, {"a": [level(energy=0.385)], "b": [level(energy=0.372)]})
    assert n["energy"] == 0
    assert count_disagreements(RECORD, {"a": [level(energy=0.40)]})["energy"] == 1


def test_missing_level_counts_against_every_field():
    n = count_disagreements(RECORD, {"a": [level(energy=0.10)]})
    assert n == {"energy": 1, "defect": 1, "charge": 1}


def test_first_matching_level_is_compared():
    n = count_disagreements(RECORD, {"a": [level(defect="V_Sn"), level()]})
    assert n["defect"] == 1


def test_three_of_four_on_one_field_removes_the_level():
    models = {"a": [level(pair="0/-1")], "b": [level(pair="0/-1")], "c": [level(pair="0/-1")], "d": [level()]}
    n = count_disagreements(RECORD, models)
    assert n == {"energy": 0, "defect": 0, "charge": 3}
    assert not in_database(n)


def test_two_of_four_keep_the_level():
    assert in_database({"energy": 2, "defect": 2, "charge": 2})
