import csv
import os
import sys

CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.csv")
MAX_MARKS = 100
WEAK_SUBJECT_LIMIT = 60   # subjects with an average below this need improvement
PASS_PERCENT = 40         # a student passes with an average of at least this

# Colours (ANSI). os.system("") switches them on in the Windows terminal.
os.system("")
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
BOLD = "\033[1m"
RESET = "\033[0m"

# ---------------------------------------------------------------- helpers
def safe_average(total, count):
    """Average that returns 0 instead of crashing when count is 0."""
    return total / count if count else 0.0


def get_grade(average):
    """Convert an average percentage into a letter grade."""
    if average >= 80:
        return "A"
    if average >= 70:
        return "B"
    if average >= 60:
        return "C"
    if average >= 50:
        return "D"
    return "F"


def print_table(headers, rows, widths):
    """Print a boxed table. Each column is centred in the given width."""
    def line(left, mid, right):
        return left + mid.join("─" * (w + 2) for w in widths) + right

    def row_text(cells, colour=""):
        parts = [f" {str(c):^{w}} " for c, w in zip(cells, widths)]
        return "│" + "│".join(colour + p + RESET if colour else p for p in parts) + "│"

    print(line("┌", "┬", "┐"))
    print(row_text(headers, CYAN))
    print(line("├", "┼", "┤"))
    for row in rows:
        print(row_text(row))
    print(line("└", "┴", "┘"))


def title(text):
    print(f"\n{GREEN}{BOLD}--- {text} ---{RESET}\n")

def pause():
    input("\nPress Enter to return to menu...")


# ----------------------------------------------------------- loading data
def load_students(path):
    """Read the CSV file.

    Returns (subjects, students). Each student is a dict:
    {"id": ..., "name": ..., "marks": {subject: mark}}
    Rows with a missing or invalid mark are skipped with a warning.
    Raises FileNotFoundError / ValueError for file-level problems.
    """
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if not header or len(header) < 3:
            raise ValueError("The CSV header must be: student_id,name,subject1,...")
        subjects = [h.strip() for h in header[2:]]

        students = []
        for line_no, row in enumerate(reader, start=2):
            if not any(cell.strip() for cell in row):
                continue  # blank line
            if len(row) != len(header):
                print(f"{YELLOW}Warning: line {line_no} skipped (wrong number of columns).{RESET}")
                continue
            try:
                marks = {}
                for subject, text in zip(subjects, row[2:]):
                    mark = float(text)
                    if not 0 <= mark <= MAX_MARKS:
                        raise ValueError(text)
                    marks[subject] = mark
            except ValueError:
                print(f"{YELLOW}Warning: line {line_no} skipped (invalid mark).{RESET}")
                continue
            students.append({"id": row[0].strip().upper(), "name": row[1].strip(), "marks": marks})

    if not students:
        raise ValueError("No valid student records were found in the file.")
    return subjects, students


def total_of(student):
    return sum(student["marks"].values())


def average_of(student):
    return safe_average(total_of(student), len(student["marks"]))


def fmt(number):
    """Show whole numbers without .0 (85.0 -> 85, 85.5 -> 85.5)."""
    return str(int(number)) if number == int(number) else f"{number:.1f}"


# ------------------------------------------------------------ menu options
def view_student(students):
    student_id = input("Enter Student ID: ").strip().upper()
    student = next((s for s in students if s["id"] == student_id), None)
    if student is None:
        print(f"{RED}No student found with ID '{student_id}'.{RESET}")
        return

    title("STUDENT PERFORMANCE")
    print(f"Student ID   : {student['id']}")
    print(f"Student Name : {student['name']}\n")

    rows = [(subject, fmt(mark)) for subject, mark in student["marks"].items()]
    print_table(["Subject", f"Marks (out of {MAX_MARKS})"], rows, [18, 18])

    total = total_of(student)
    maximum = MAX_MARKS * len(student["marks"])
    average = average_of(student)
    best = max(student["marks"], key=student["marks"].get)
    worst = min(student["marks"], key=student["marks"].get)

    print(f"\nTotal Marks : {fmt(total)} / {maximum}")
    print(f"Average     : {average:.2f} %")
    print(f"Grade       : {get_grade(average)}\n")
    print(f"{GREEN}Strongest Subject :{RESET} {best} ({fmt(student['marks'][best])})")
    print(f"{GREEN}Weakest Subject   :{RESET} {worst} ({fmt(student['marks'][worst])})")

def subject_stats(subjects, students):
    """Return one row of statistics per subject."""
    stats = []
    for subject in subjects:
        marks = [s["marks"][subject] for s in students]
        stats.append({
            "subject": subject,
            "count": len(marks),
            "average": safe_average(sum(marks), len(marks)),
            "highest": max(marks),
            "lowest": min(marks),
        })
    return stats


def view_subjects(subjects, students):
    stats = subject_stats(subjects, students)
    title("SUBJECT-WISE ANALYSIS")

    rows = [(s["subject"], s["count"], f"{s['average']:.2f}", fmt(s["highest"]), fmt(s["lowest"]))
            for s in stats]
    print_table(["Subject", "Total Students", "Average Marks (%)", "Highest", "Lowest"],
                rows, [16, 14, 18, 8, 8])

    weak = [s["subject"] for s in stats if s["average"] < WEAK_SUBJECT_LIMIT]
    print(f"\n{GREEN}Subjects requiring improvement (Average < {WEAK_SUBJECT_LIMIT}%):{RESET}")
    print(", ".join(weak) if weak else "None")

    best = max(stats, key=lambda s: s["average"])
    worst = min(stats, key=lambda s: s["average"])
    print(f"\n{GREEN}Best Performing Subject   :{RESET} {best['subject']} ({best['average']:.2f} %)")
    print(f"{GREEN}Lowest Performing Subject :{RESET} {worst['subject']} ({worst['average']:.2f} %)")


def ranked(students):
    """Students sorted by average, highest first."""
    return sorted(students, key=average_of, reverse=True)


def view_ranking(students):
    title("CLASS RANKING")
    ordered = ranked(students)

    rows = []
    rank = 0
    previous = None
    for position, student in enumerate(ordered, start=1):
        average = round(average_of(student), 2)
        if average != previous:       # equal averages share the same rank
            rank = position
            previous = average
        rows.append((rank, student["id"], student["name"], f"{average:.2f}", get_grade(average)))
    print_table(["Rank", "Student ID", "Student Name", "Average (%)", "Grade"],
                rows, [6, 12, 20, 14, 7])

    top, bottom = ordered[0], ordered[-1]
    print(f"\n{GREEN}Highest Performer :{RESET} {top['name']} ({average_of(top):.2f} %)")
    print(f"{GREEN}Lowest Performer  :{RESET} {bottom['name']} ({average_of(bottom):.2f} %)")


def view_summary(subjects, students):
    title("CLASS SUMMARY")
    averages = [average_of(s) for s in students]
    class_average = safe_average(sum(averages), len(averages))
    passed = sum(1 for a in averages if a >= PASS_PERCENT)

    print(f"Total Students : {len(students)}")
    print(f"Class Average  : {class_average:.2f} % (Grade {get_grade(class_average)})")
    print(f"Passed         : {passed}")
    print(f"Failed         : {len(students) - passed}\n")

    # How many students got each grade
    counts = {g: 0 for g in "ABCDF"}
    for a in averages:
        counts[get_grade(a)] += 1
    print_table(["Grade", "Students"], [(g, n) for g, n in counts.items()], [8, 10])

    print("\nSubject-wise class averages:")
    for s in subject_stats(subjects, students):
        print(f"  {s['subject']:<16}: {s['average']:.2f} %")


# -------------------------------------------------------------- main loop
def show_menu():
    print(f"\n{CYAN}{BOLD}{'=' * 15}  STUDENT PERFORMANCE ANALYZER  {'=' * 15}{RESET}")
    print("1. View Student Performance")
    print("2. View Subject-wise Analysis")
    print("3. View Class Ranking")
    print("4. View Class Summary")
    print("5. Exit")
    print("=" * 66)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else CSV_FILE
    try:
        subjects, students = load_students(path)
    except FileNotFoundError:
        print(f"{RED}Error: data file not found: {path}{RESET}")
        return
    except (ValueError, csv.Error) as error:
        print(f"{RED}Error: could not read the data file. {error}{RESET}")
        return

    while True:
        show_menu()
        choice = input(f"{YELLOW}Enter your choice (1-5): {RESET}").strip()

        if choice == "1":
            view_student(students)
        elif choice == "2":
            view_subjects(subjects, students)
        elif choice == "3":
            view_ranking(students)
        elif choice == "4":
            view_summary(subjects, students)
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print(f"{RED}Invalid choice '{choice}'. Please enter a number from 1 to 5.{RESET}")
            continue
        pause()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")
        