import os

from scheduler import (
    load_subjects,
    load_availability,
    generate_timetable,
    format_plan,
    save_plan,
)


def show_menu():
    print("\nSTUDY TIMETABLE SCHEDULER")
    print("1. Load study data")
    print("2. Generate timetable")
    print("3. View timetable")
    print("4. Save timetable")
    print("5. Exit")


def main():
    subjects = []
    availability = []
    timetable = None

    while True:
        show_menu()
        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            subjects = load_subjects("data/subjects.csv")
            availability = load_availability("data/availability.csv")
            timetable = None

            if subjects and availability:
                print("Study data loaded successfully.")
            else:
                print("Unable to load all study data.")

        elif choice == "2":
            if not subjects or not availability:
                print("Please load study data first.")
            else:
                timetable = generate_timetable(subjects, availability)
                print("Timetable generated successfully.")

        elif choice == "3":
            if timetable is None:
                print("Please generate a timetable first.")
            else:
                print(format_plan(timetable))

        elif choice == "4":
            if timetable is None:
                print("Please generate a timetable first.")
            else:
                os.makedirs("output", exist_ok=True)
                save_plan(timetable, "output/plan.csv")

        elif choice == "5":
            print("Thank you for using the Study Timetable Scheduler.")
            break

        else:
            print("Invalid choice. Please select a number between 1 and 5.")


if __name__ == "__main__":
    main()