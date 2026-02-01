import csv
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent
CSV_PATH = OUT / "students.csv"

def compute_final_score(midterm, assignment, attendance, study_hours, behavior_score):
    final_score = (
        0.40 * midterm
        + 0.25 * assignment
        + 0.15 * attendance
        + 0.10 * (study_hours / 8.0 * 100.0)
        + 0.10 * (behavior_score / 5.0 * 100.0)
    )
    return round(final_score, 2)

def generate(n=500, out_csv=CSV_PATH):
    header = [
        "student_id",
        "attendance_pct",
        "study_time_hrs",
        "behavior_score",
        "midterm_marks",
        "assignment_marks",
        "extracurricular_sports",
        "final_score",
        "pass_flag"
    ]
    rows = []
    for i in range(1, n+1):
        attendance = round(random.uniform(30, 100), 2)
        study = round(random.uniform(0, 8), 2)
        behavior = random.randint(1, 5)
        midterm = round(random.uniform(0, 100), 2)
        assignment = round(random.uniform(0, 100), 2)
        sports = random.choice([0, 1])
        final_score = compute_final_score(midterm, assignment, attendance, study, behavior)
        pass_flag = 1 if final_score >= 40.0 else 0
        rows.append([
            f"S{i:04d}", attendance, study, behavior, midterm, assignment, sports, final_score, pass_flag
        ])

    with open(out_csv, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {out_csv}")

if __name__ == "__main__":
    generate(1000)
