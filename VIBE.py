# Jamie Guyer
# CIS261
# Student Grade Calculator

import os
import sys

# File name for storing student records
DATA_FILE = "student_grades.txt"

#Utility function
class ExitRequested(Exception):
    pass


def read_line(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except EOFError:
        raise ExitRequested


def calculate_average(test1: float, test2: float, test3: float) -> float:
    return (test1 + test2 + test3) / 3


def calculate_letter_grade(average: float) -> str:
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def get_score(prompt: str) -> float:
    while True:
        try:
            score = float(read_line(prompt).strip())
        except (ValueError, TypeError):
            print("Please enter a valid number.")
            continue

        if 0 <= score <= 100:
            return score
        print("Score must be between 0 and 100.")


def create_student() -> dict:
    while True:
        name = read_line("Enter student name: ").strip()
        if name and "|" not in name:
            break
        print("Student name cannot be blank or contain '|'.")

    while True:
        student_id = read_line("Enter student ID: ").strip()
        if student_id and "|" not in student_id:
            break
        print("Student ID cannot be blank or contain '|'.")

    test1 = get_score("Enter Test 1 score: ")
    test2 = get_score("Enter Test 2 score: ")
    test3 = get_score("Enter Test 3 score: ")
    average = calculate_average(test1, test2, test3)

    return {
        "name": name,
        "id": student_id,
        "test1": test1,
        "test2": test2,
        "test3": test3,
        "average": average,
        "grade": calculate_letter_grade(average),
    }


def save_students(students: list[dict]) -> bool:
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            for student in students:
                line = "|".join(
                    (
                        student["name"],
                        student["id"],
                        f'{student["test1"]:.2f}',
                        f'{student["test2"]:.2f}',
                        f'{student["test3"]:.2f}',
                        f'{student["average"]:.2f}',
                        student["grade"],
                    )
                )
                file.write(line + "\n")
        print(f'Successfully saved {len(students)} student record(s) to "{DATA_FILE}".')
        return True
    except OSError as error:
        print(f'Error saving "{DATA_FILE}": {error}')
        return False


def load_students() -> list[dict]:
    if not os.path.exists(DATA_FILE):
        return []

    students: list[dict] = []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            for line in file:
                fields = line.rstrip("\r\n").split("|")
                if len(fields) != 7:
                    print("Warning: Skipped a record with an invalid pipe-delimited format.")
                    continue
                name, student_id, test1_text, test2_text, test3_text, _, _ = fields
                try:
                    test1 = float(test1_text)
                    test2 = float(test2_text)
                    test3 = float(test3_text)
                except ValueError:
                    print("Warning: Skipped a record with invalid test scores.")
                    continue
                average = calculate_average(test1, test2, test3)
                students.append(
                    {
                        "name": name,
                        "id": student_id,
                        "test1": test1,
                        "test2": test2,
                        "test3": test3,
                        "average": average,
                        "grade": calculate_letter_grade(average),
                    }
                )
    except OSError as error:
        print(f'Error loading "{DATA_FILE}": {error}')
    except UnicodeDecodeError:
        print(f'Error loading "{DATA_FILE}": file contains invalid text encoding.')
    return students


def display_students(students: list[dict]) -> None:
    if not students:
        print("\nNo student records.")
        return

    headers = ["Name", "ID", "Test 1", "Test 2", "Test 3", "Average", "Grade"]
    rows = [
        [
            student["name"],
            student["id"],
            f'{student["test1"]:.2f}',
            f'{student["test2"]:.2f}',
            f'{student["test3"]:.2f}',
            f'{student["average"]:.2f}',
            student["grade"],
        ]
        for student in students
    ]
    widths = [
        max(len(headers[index]), *(len(str(row[index])) for row in rows))
        for index in range(len(headers))
    ]

    print()
    print("  ".join(headers[index].ljust(widths[index]) for index in range(len(headers))))
    print("  ".join("-" * width for width in widths))
    for row in rows:
        print("  ".join(str(row[index]).ljust(widths[index]) for index in range(len(row))))


def display_statistics(students: list[dict]) -> None:
    if not students:
        print("\nNo student records.")
        return

    highest = max(students, key=lambda student: student["average"])
    lowest = min(students, key=lambda student: student["average"])
    class_average = sum(student["average"] for student in students) / len(students)

    print("\nClass Statistics")
    print(f'Highest Average: {highest["average"]:.2f} ({highest["name"]})')
    print(f'Lowest Average:  {lowest["average"]:.2f} ({lowest["name"]})')
    print(f"Class Average:   {class_average:.2f}")


def search_students(students: list[dict]) -> None:
    query = read_line("Enter student name to search: ").strip().casefold()
    if not query:
        print("Search name cannot be blank.")
        return

    matches = [
        student
        for student in students
        if query in student["name"].casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print(f'No students found matching "{query}".')


def read_menu_choice() -> str:
    print(
        "\n1. Add student\n"
        "2. Display all students\n"
        "3. Class statistics\n"
        "4. Search by name\n"
        "5. Save records\n"
        "ESC. Exit"
    )

    if os.name == "nt":
        import msvcrt

        key = msvcrt.getwch()
        if key == "\x1b":
            raise ExitRequested
        return key

    if not sys.stdin.isatty():
        line = sys.stdin.readline()
        if not line:
            raise ExitRequested
        return line.strip()

    import termios
    import tty

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        key = os.read(fd, 1)
        if key == b"\x1b":
            raise ExitRequested
        try:
            return key.decode("utf-8")
        except UnicodeDecodeError:
            return ""
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


def main() -> None:
    students = load_students()
    print("Student Grade Calculator")
    if students:
        print(f"Loaded {len(students)} student record(s).")

    while True:
        try:
            choice = read_menu_choice()
            if choice == "1":
                student = create_student()
                students.append(student)
                saved = save_students(students)
                display_students([student])
                if saved:
                    print("Student added and all records were saved.")
                else:
                    print("Student was added, but saving to the file failed.")
            elif choice == "2":
                display_students(students)
            elif choice == "3":
                display_statistics(students)
            elif choice == "4":
                search_students(students)
            elif choice == "5":
                save_students(students)
            else:
                print("Invalid choice. Please select 1-5 or press ESC.")
        except ExitRequested:
            print("\nExiting Student Grade Calculator.")
            break
        except (KeyboardInterrupt, EOFError):
            print("\nExiting Student Grade Calculator.")
            break
        except OSError as error:
            print(f"File error: {error}")


if __name__ == "__main__":
    main()
