import csv
import sys
from pathlib import Path

# ---------------------------------------------------------
# Paths
# ---------------------------------------------------------
BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parent

sys.path.insert(0, str(BACKEND_DIR))

# ---------------------------------------------------------
# Existing project imports
# ---------------------------------------------------------
from app.models.models import Project
from app.database import SessionLocal


# ---------------------------------------------------------
# CSV location
# ---------------------------------------------------------
CSV_FILE = PROJECT_ROOT / "land_acquisition_data.csv"


# ---------------------------------------------------------
# Helpers
# ---------------------------------------------------------
def to_float(value, default=0.0):
    if value is None or str(value).strip() == "":
        return default

    try:
        return float(str(value).strip())
    except (ValueError, TypeError):
        return default


def to_int(value, default=0):
    if value is None or str(value).strip() == "":
        return default

    try:
        return int(float(str(value).strip()))
    except (ValueError, TypeError):
        return default


def clean_string(value, default=""):
    if value is None:
        return default

    return str(value).strip()


# ---------------------------------------------------------
# Convert possession percentage to DB string
# ---------------------------------------------------------
def get_possession_status(value):
    percentage = to_float(value)

    if percentage >= 90:
        return "Completed"

    if percentage > 0:
        return "In Progress"

    return "Not Commenced"


# ---------------------------------------------------------
# Convert legal cases to status
# ---------------------------------------------------------
def get_legal_status(value):
    cases = to_int(value)

    if cases > 0:
        return "Active Dispute"

    return "No Active Dispute"


# ---------------------------------------------------------
# Convert compensation percentage to status
# ---------------------------------------------------------
def get_compensation_status(value):
    percentage = to_float(value)

    if percentage >= 90:
        return "Completed"

    if percentage > 0:
        return "In Progress"

    return "Pending"


# ---------------------------------------------------------
# Import projects
# ---------------------------------------------------------
def seed_projects():

    if not CSV_FILE.exists():
        print("\nERROR: CSV file not found:")
        print(CSV_FILE)
        print("\nPut land_acquisition_data.csv here:")
        print(PROJECT_ROOT)
        return

    db = SessionLocal()

    inserted = 0
    skipped = 0
    failed = 0

    try:

        with open(
            CSV_FILE,
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            if not reader.fieldnames:
                print("ERROR: CSV has no columns.")
                return

            print("\nCSV columns detected:")

            for column in reader.fieldnames:
                print(f"  - {column}")

            print("\nStarting import...\n")

            # -----------------------------------------------------
            # Process every CSV row
            # -----------------------------------------------------
            for row_number, row in enumerate(reader, start=2):

                try:

                    project_id = clean_string(
                        row.get("project_id")
                    )

                    if not project_id:

                        print(
                            f"Skipping row {row_number}: "
                            "missing project_id"
                        )

                        skipped += 1
                        continue

                    # -------------------------------------------------
                    # Check if project already exists
                    # -------------------------------------------------
                    existing = (
                        db.query(Project)
                        .filter(
                            Project.project_id == project_id
                        )
                        .first()
                    )

                    if existing:

                        skipped += 1
                        continue

                    # -------------------------------------------------
                    # Project name
                    # -------------------------------------------------
                    project_name = clean_string(
                        row.get("project_name")
                    )

                    if not project_name:

                        project_name = (
                            f"{clean_string(row.get('project_type'), 'Land Acquisition')} "
                            f"Project {project_id}"
                        )

                    # -------------------------------------------------
                    # Create Project
                    # -------------------------------------------------
                    project = Project(

                        project_id=project_id,

                        project_name=project_name,

                        project_type=clean_string(
                            row.get("project_type"),
                            "Land Acquisition"
                        ),

                        state=clean_string(
                            row.get("state"),
                            "Unknown"
                        ),

                        district=clean_string(
                            row.get("district"),
                            "Unknown"
                        ),

                        land_area_ha=to_float(
                            row.get("land_area_hectares")
                        ),

                        affected_families=to_int(
                            row.get("affected_families")
                        ),

                        # ---------------------------------------------
                        # Administrative
                        # ---------------------------------------------
                        documentation_completion_pct=to_float(
                            row.get(
                                "documentation_completion_pct"
                            )
                        ),

                        approval_delay_days=to_int(
                            row.get(
                                "approval_delay_days"
                            )
                        ),

                        approval_status=(
                            "Pending"
                            if to_int(
                                row.get("pending_approvals")
                            ) > 0
                            else "Approved"
                        ),

                        # ---------------------------------------------
                        # Compensation
                        # ---------------------------------------------
                        compensation_progress_pct=to_float(
                            row.get(
                                "compensation_disbursed_pct"
                            )
                        ),

                        compensation_status=get_compensation_status(
                            row.get(
                                "compensation_disbursed_pct"
                            )
                        ),

                        # ---------------------------------------------
                        # Legal
                        # ---------------------------------------------
                        legal_dispute_count=to_int(
                            row.get("legal_cases")
                        ),

                        legal_dispute_status=get_legal_status(
                            row.get("legal_cases")
                        ),

                        # ---------------------------------------------
                        # Rehabilitation
                        # ---------------------------------------------
                        rehabilitation_progress_pct=to_float(
                            row.get(
                                "rehabilitation_progress_pct"
                            )
                        ),

                        # ---------------------------------------------
                        # Possession
                        # ---------------------------------------------
                        possession_status=get_possession_status(
                            row.get(
                                "possession_progress_pct"
                            )
                        ),

                        # ---------------------------------------------
                        # Stakeholder
                        # ---------------------------------------------
                        stakeholder_responsiveness_score=to_float(
                            row.get(
                                "stakeholder_response_score"
                            )
                        ),

                        # ---------------------------------------------
                        # Default model field
                        # ---------------------------------------------
                        historical_authority_performance_score=5.0,

                        # ---------------------------------------------
                        # Data provenance
                        # ---------------------------------------------
                        is_synthetic=True,

                        dataset_version="v1.0-synthetic-demo",

                        data_completeness_pct=100.0,
                    )

                    db.add(project)

                    inserted += 1

                    # -------------------------------------------------
                    # Commit every 100 records
                    # -------------------------------------------------
                    if inserted % 100 == 0:

                        db.commit()

                        print(
                            f"Inserted {inserted} projects..."
                        )

                except Exception as e:

                    db.rollback()

                    failed += 1

                    print(
                        f"ERROR on row {row_number}: {e}"
                    )

            # ---------------------------------------------------------
            # Final commit
            # ---------------------------------------------------------
            db.commit()

            # ---------------------------------------------------------
            # Count records
            # ---------------------------------------------------------
            total_projects = (
                db.query(Project).count()
            )

            print("\n" + "=" * 55)
            print("IMPORT COMPLETE")
            print("=" * 55)

            print(f"Inserted this run : {inserted}")
            print(f"Skipped           : {skipped}")
            print(f"Failed            : {failed}")
            print(f"Total projects DB : {total_projects}")

            print("=" * 55)

    except Exception as e:

        db.rollback()

        print("\nDATABASE ERROR:")
        print(e)

    finally:

        db.close()


# ---------------------------------------------------------
# Main
# ---------------------------------------------------------
if __name__ == "__main__":
    seed_projects()