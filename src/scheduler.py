import csv
from datetime import datetime, timedelta

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _to_minutes(time_str):
    t = datetime.strptime(time_str, "%H:%M")
    return t.hour * 60 + t.minute


def load_subjects(file):
    subjects = []
    try:
        with open(file, "r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            for row_number, row in enumerate(reader, start=2):
                try:
                    subject = row["subject"].strip()
                    difficulty = int(row["difficulty"])
                    weekly_hours = float(row["weekly_hours"])
                    exam_date = datetime.strptime(row["exam_date"].strip(), "%Y-%m-%d").date()
                    priority = int(row["priority"])

                    if not subject:
                        raise ValueError("Subject name cannot be empty")
                    if not (1 <= difficulty <= 5):
                        raise ValueError("Difficulty must be between 1 and 5")
                    if weekly_hours <= 0:
                        raise ValueError("Weekly hours must be greater than zero")
                    if priority < 1:
                        raise ValueError("Priority must be greater than zero")

                    subjects.append({
                        "subject": subject,
                        "difficulty": difficulty,
                        "weekly_hours": weekly_hours,
                        "exam_date": exam_date,
                        "priority": priority,
                    })
                except (ValueError, TypeError, KeyError, AttributeError) as error:
                    print("Invalid subject row", row_number, ":", error)
    except FileNotFoundError:
        print("Error: Subjects file was not found.")

    if not subjects:
        print("No valid subjects were loaded.")
    return subjects

    
def load_availability(file):
    availability = []
    try:
        with open(file, "r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            for row_number, row in enumerate(reader, start=2):
                try:
                    day = row["day"].strip().capitalize()
                    start_time = row["start_time"].strip()
                    end_time = row["end_time"].strip()

                    if day not in DAYS:
                        raise ValueError("Invalid day")
                    if _to_minutes(start_time) >= _to_minutes(end_time):
                        raise ValueError("End time must be later than start time")

                    availability.append({
                        "day": day,
                        "start_time": start_time,
                        "end_time": end_time,
                    })
                except (ValueError, KeyError, AttributeError) as error:
                    print("Invalid availability row", row_number, ":", error)
    except FileNotFoundError:
        print("Error: Availability file was not found.")

    if not availability:
        print("No valid availability periods were loaded.")
    return availability


def calculate_priority(subject, remaining_hours=None):
    if remaining_hours is None:
        remaining_hours = subject["weekly_hours"]

    days_left = (subject["exam_date"] - datetime.today().date()).days

    if days_left < 0:
        exam_urgency = 0
    elif days_left <= 3:
        exam_urgency = 10
    elif days_left <= 7:
        exam_urgency = 7
    elif days_left <= 14:
        exam_urgency = 5
    elif days_left <= 30:
        exam_urgency = 3
    else:
        exam_urgency = 1

    return (
        (subject["difficulty"] * 3)
        + (remaining_hours * 2)
        + exam_urgency
        + (7 - subject["priority"])
    )


def has_conflict(block, existing_blocks, availability):
    day = block["day"]
    subject = block["subject"]
    start_min = _to_minutes(block["start_time"])
    end_min = _to_minutes(block["end_time"])
    duration = (end_min - start_min) / 60

    if duration < 1 or duration > 2:
        return True

    in_slot = any(
        slot["day"] == day
        and start_min >= _to_minutes(slot["start_time"])
        and end_min <= _to_minutes(slot["end_time"])
        for slot in availability
    )
    if not in_slot:
        return True

    daily_hours = 0
    subject_daily_hours = 0
    weekly_hours = 0

    for existing in existing_blocks:
        ex_start = _to_minutes(existing["start_time"])
        ex_end = _to_minutes(existing["end_time"])
        ex_duration = (ex_end - ex_start) / 60

        if existing["day"] == day:
            daily_hours += ex_duration
            if existing["subject"] == subject:
                subject_daily_hours += ex_duration

            if start_min < ex_end and end_min > ex_start:
                return True
            if start_min >= ex_end and start_min - ex_end < 30:
                return True
            if end_min <= ex_start and ex_start - end_min < 30:
                return True

        if existing["subject"] == subject:
            weekly_hours += ex_duration

    if daily_hours + duration > 6:
        return True
    if subject_daily_hours + duration > 2:
        return True
    if weekly_hours + duration > block["weekly_hours"]:
        return True

    return False


def generate_timetable(subjects, availability):
    timetable = {"blocks": [], "unscheduled": []}
    remaining_hours = {s["subject"]: s["weekly_hours"] for s in subjects}

    sorted_subjects = sorted(
        subjects,
        key=lambda s: calculate_priority(s, remaining_hours[s["subject"]]),
        reverse=True,
    )

    for subject in sorted_subjects:
        name = subject["subject"]
        needed = remaining_hours[name]

        for slot in availability:
            if needed < 1:
                break

            slot_start = datetime.strptime(slot["start_time"], "%H:%M")
            slot_end = datetime.strptime(slot["end_time"], "%H:%M")
            current_time = slot_start

            while current_time < slot_end and needed >= 1:
                duration = min(2, needed)
                end_time = current_time + timedelta(hours=duration)

                if end_time > slot_end:
                    break

                block = {
                    "subject": name,
                    "day": slot["day"],
                    "start_time": current_time.strftime("%H:%M"),
                    "end_time": end_time.strftime("%H:%M"),
                    "hours": duration,
                    "weekly_hours": subject["weekly_hours"],
                }

                if not has_conflict(block, timetable["blocks"], availability):
                    timetable["blocks"].append(block)
                    needed -= duration
                    remaining_hours[name] = needed
                    current_time = end_time + timedelta(minutes=30)
                else:
                    current_time += timedelta(minutes=30)

        if needed > 0:
            timetable["unscheduled"].append({"subject": name, "hours_needed": needed})

    return timetable


def format_plan(timetable):
    lines = ["\nWEEKLY STUDY TIMETABLE"]

    for day in DAYS:
        lines.append(f"\n{day.upper()}")
        day_blocks = sorted(
            [b for b in timetable["blocks"] if b["day"] == day],
            key=lambda b: b["start_time"],
        )

        if not day_blocks:
            lines.append("No study sessions scheduled.")
        else:
            for block in day_blocks:
                lines.append(
                    f"{block['start_time']} - {block['end_time']} | {block['subject']} | {block['hours']} hours"
                )

    lines.append("\nUNSCHEDULED SUBJECTS")
    if not timetable["unscheduled"]:
        lines.append("All study hours were successfully scheduled.")
    else:
        for item in timetable["unscheduled"]:
            lines.append(f"{item['subject']}: {item['hours_needed']} hours remaining")

    return "\n".join(lines) + "\n"


def save_plan(timetable, file):
    try:
        with open(file, "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(["Type", "Day", "Start Time", "End Time", "Subject", "Hours"])

            for block in timetable["blocks"]:
                writer.writerow([
                    "Scheduled",
                    block["day"],
                    block["start_time"],
                    block["end_time"],
                    block["subject"],
                    block["hours"],
                ])

            for item in timetable["unscheduled"]:
                writer.writerow([
                    "Unscheduled",
                    "",
                    "",
                    "",
                    item["subject"],
                    item["hours_needed"],
                ])

        print("Timetable successfully saved to", file)
    except OSError as error:
        print("Error saving timetable:", error)