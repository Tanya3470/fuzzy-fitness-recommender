import pytest
from fuzzy_engine import recommend, trap, RULES

def test_rule_count():
    assert len(RULES) == 27

def test_trap_shape():
    assert trap(5, 0, 2, 4, 6) == 0.5 and trap(3, 0, 2, 4, 6) == 1.0

def test_tired_sedentary_gets_rest():
    assert recommend(3, 500, 1)["label"] == "Rest & recovery"

def test_fit_rested_gets_intense():
    assert recommend(9, 16000, 9)["label"] == "Intense workout"

def test_poor_sleep_caps_intensity():
    assert recommend(4, 18000, 10)["score"] < 50

def test_invalid_input():
    with pytest.raises(ValueError):
        recommend(20, 1000, 5)
