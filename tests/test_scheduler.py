import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from scheduler import has_conflict, generate_timetable, load_subjects

AVAILABILITY = [{"day": "Monday", "start_time": "08:00", "end_time": "20:00"}]


def make_block(subject, start, end, weekly_hours=10):
    return {"subject": subject, "day": "Monday", "start_time": start,
            "end_time": end, "weekly_hours": weekly_hours}


def test_valid_block_has_no_conflict():
    assert has_conflict(make_block("Math", "09:00", "11:00"), [], AVAILABILITY) is False


def test_overlap_is_detected():
    existing = [make_block("Math", "09:00", "11:00")]
    assert has_conflict(make_block("Physics", "10:00", "12:00"), existing, AVAILABILITY) is True


def test_block_outside_availability_is_rejected():
    assert has_conflict(make_block("Math", "21:00", "22:00"), [], AVAILABILITY) is True


def test_break_rule_is_enforced():
    existing = [make_block("Math", "09:00", "11:00")]
    assert has_conflict(make_block("Physics", "11:10", "12:10"), existing, AVAILABILITY) is True


def test_daily_limit_is_respected():
    existing = [
        make_block("A", "08:00", "10:00"),
        make_block("B", "10:30", "12:30"),
        make_block("C", "13:00", "15:00"),
    ]
    assert has_conflict(make_block("D", "15:30", "16:30"), existing, AVAILABILITY) is True


def test_unscheduled_hours_are_reported():
    subjects = [{"subject": "Math", "difficulty": 3, "weekly_hours": 3,
                 "exam_date": date(2030, 1, 1), "priority": 1}]
    availability = [{"day": "Monday", "start_time": "09:00", "end_time": "11:00"}]
    timetable = generate_timetable(subjects, availability)
    assert len(timetable["blocks"]) == 1
    assert timetable["unscheduled"][0]["hours_needed"] == 1


def test_missing_file_returns_empty_list():
    assert load_subjects("does_not_exist.csv") == []