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