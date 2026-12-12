import pytest

from app.spaced import ReviewState, next_state


def test_first_successful_review_gives_one_day():
    new = next_state(ReviewState(2.5, 0, 0), 4)
    
    assert new.interval_days == 1
    assert new.repetitions == 1


def test_second_successful_review_gives_six_day():
    new = next_state(ReviewState(2.5, 1, 1), 4)
    
    assert new.interval_days == 6
    assert new.repetitions == 2


def test_third_review_multiplies_by_ease():
    new = next_state(ReviewState(2.5, 6, 2), 4)
    
    assert new.interval_days == 15


def test_failure_resets_progress_but_keeps_ease():
    new = next_state(ReviewState(2.3, 15, 4), 2)
    
    assert new == ReviewState(2.3, 1, 0)


def test_perfect_answer_increases_ease():
    new = next_state(ReviewState(2.5, 0, 0), 5)
    
    assert new.ease_factor == pytest.approx(2.6)


def test_ease_never_drops_below_minimum():
    new = next_state(ReviewState(1.3, 6, 2), 3)
    
    assert new.ease_factor == 1.3


def test_invalid_quality_is_rejected():
    with pytest.raises(ValueError):
        next_state(ReviewState(2.5, 0, 0), 6)