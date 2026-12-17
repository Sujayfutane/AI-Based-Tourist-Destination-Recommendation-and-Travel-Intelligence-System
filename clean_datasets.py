# ============================================================
# AI-BASED TOURIST DESTINATION RECOMMENDATION
# AND TRAVEL INTELLIGENCE SYSTEM
#
# CSV DATA CLEANING AND VALIDATION SCRIPT
# ============================================================

import pandas as pd
import numpy as np
from pathlib import Path
import shutil
from datetime import datetime

# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DATASET_DIR = BASE_DIR / "dataset"

BACKUP_DIR = DATASET_DIR / "backup"

REPORT_FILE = DATASET_DIR / "data_cleaning_report.csv"

# ============================================================
# 2. MISSING VALUE CONFIGURATION
# ============================================================

MISSING_VALUES = [
    "",
    " ",
    "NA",
    "N/A",
    "NULL",
    "null",
    "None",
    "none",
    "NaN",
    "nan",
    "NAN",
    "missing",
    "Missing",
    "unknown",
    "Unknown"
]

# ============================================================
# 3. CREATE BACKUP
# ============================================================

def create_backup(file_path):

    BACKUP_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    backup_path = (
        BACKUP_DIR /
        f"{file_path.stem}_{timestamp}{file_path.suffix}"
    )

    shutil.copy2(
        file_path,
        backup_path
    )

    return backup_path


# ============================================================
# 4. CLEAN INDIVIDUAL CSV FILE
# ============================================================

def clean_csv(file_path):

    print("\n" + "=" * 65)

    print(f"Processing: {file_path.name}")

    print("=" * 65)

    try:

        # Read CSV
        df = pd.read_csv(
            file_path,
            keep_default_na=True,
            na_values=MISSING_VALUES
        )

        original_rows = len(df)

        original_columns = len(df.columns)

        original_missing = int(
            df.isna().sum().sum()
        )

        print("Original Rows:", original_rows)

        print("Original Columns:", original_columns)

        print("Original Missing Values:", original_missing)

        # Create backup before modifying
        if original_missing > 0:

            backup_path = create_backup(
                file_path
            )

            print("Backup Created:", backup_path.name)

        # ----------------------------------------------------
        # REMOVE COMPLETELY EMPTY ROWS
        # ----------------------------------------------------

        df.dropna(
            how="all",
            inplace=True
        )

        # ----------------------------------------------------
        # REMOVE COMPLETELY EMPTY COLUMNS
        # ----------------------------------------------------

        df.dropna(
            axis=1,
            how="all",
            inplace=True
        )

        # ----------------------------------------------------
        # CLEAN STRING VALUES
        # ----------------------------------------------------

        for column in df.columns:

            if df[column].dtype == "object":

                df[column] = (
                    df[column]
                    .astype("string")
                    .str.strip()
                )

                df[column] = df[column].replace(
                    r"^\s*$",
                    pd.NA,
                    regex=True
                )

                df[column] = df[column].replace(
                    {
                        "NA": pd.NA,
                        "N/A": pd.NA,
                        "NULL": pd.NA,
                        "null": pd.NA,
                        "None": pd.NA,
                        "none": pd.NA,
                        "NaN": pd.NA,
                        "nan": pd.NA,
                        "NAN": pd.NA,
                        "missing": pd.NA,
                        "Missing": pd.NA,
                        "unknown": pd.NA,
                        "Unknown": pd.NA
                    }
                )

        # ----------------------------------------------------
        # FILL MISSING VALUES
        # ----------------------------------------------------

        for column in df.columns:

            missing_count = int(
                df[column].isna().sum()
            )

            if missing_count == 0:
                continue

            if pd.api.types.is_numeric_dtype(
                df[column]
            ):

                median_value = df[column].median()

                if pd.notna(median_value):

                    df[column] = df[column].fillna(
                        median_value
                    )

                else:

                    print(
                        f"WARNING: {column} contains "
                        "missing numeric values and "
                        "has no valid median."
                    )

            else:

                mode_values = df[column].mode(
                    dropna=True
                )

                if not mode_values.empty:

                    df[column] = df[column].fillna(
                        mode_values.iloc[0]
                    )

                else:

                    print(
                        f"WARNING: {column} contains "
                        "only missing values."
                    )

        # ----------------------------------------------------
        # REMOVE DUPLICATE ROWS
        # ----------------------------------------------------

        duplicate_count = int(
            df.duplicated().sum()
        )

        if duplicate_count > 0:

            df.drop_duplicates(
                inplace=True
            )

        # ----------------------------------------------------
        # FINAL VALIDATION
        # ----------------------------------------------------

        remaining_missing = int(
            df.isna().sum().sum()
        )

        final_rows = len(df)

        final_columns = len(df.columns)

        # ----------------------------------------------------
        # SAVE CLEANED CSV
        # SAME NAME AND SAME LOCATION
        # ----------------------------------------------------

        df.to_csv(
            file_path,
            index=False,
            encoding="utf-8"
        )

        print("\nCleaning Completed!")

        print("Final Rows:", final_rows)

        print("Final Columns:", final_columns)

        print("Duplicates Removed:", duplicate_count)

        print("Remaining Missing Values:", remaining_missing)

        print("Updated File:", file_path)

        return {

            "File Name": file_path.name,

            "Original Rows": original_rows,

            "Final Rows": final_rows,

            "Original Columns": original_columns,

            "Final Columns": final_columns,

            "Original Missing Values": original_missing,

            "Duplicates Removed": duplicate_count,

            "Remaining Missing Values": remaining_missing,

            "Status": (
                "SUCCESS"
                if remaining_missing == 0
                else "REVIEW REQUIRED"
            )

        }

    except Exception as error:

        print(
            f"ERROR processing {file_path.name}: {error}"
        )

        return {

            "File Name": file_path.name,

            "Original Rows": 0,

            "Final Rows": 0,

            "Original Columns": 0,

            "Final Columns": 0,

            "Original Missing Values": 0,

            "Duplicates Removed": 0,

            "Remaining Missing Values": -1,

            "Status": f"FAILED: {error}"

        }


# ============================================================
# 5. CLEAN ALL CSV FILES
# ============================================================

def clean_all_datasets():

    print("\n")
    print("=" * 65)

    print("TOURISM DATASET CLEANING SYSTEM")

    print("=" * 65)

    if not DATASET_DIR.exists():

        print(
            "\nERROR: Dataset folder not found!"
        )

        print(DATASET_DIR)

        return

    csv_files = sorted(
        DATASET_DIR.glob("*.csv")
    )

    if not csv_files:

        print(
            "\nNo CSV files found in dataset folder."
        )

        return

    print(
        f"\nTotal CSV files found: {len(csv_files)}"
    )

    reports = []

    for file_path in csv_files:

        report = clean_csv(
            file_path
        )

        reports.append(report)

    # --------------------------------------------------------
    # GENERATE CLEANING REPORT
    # --------------------------------------------------------

    report_df = pd.DataFrame(
        reports
    )

    report_df.to_csv(
        REPORT_FILE,
        index=False,
        encoding="utf-8"
    )

    # --------------------------------------------------------
    # FINAL SUMMARY
    # --------------------------------------------------------

    print("\n")
    print("=" * 65)

    print("FINAL DATA CLEANING SUMMARY")

    print("=" * 65)

    print(
        report_df.to_string(index=False)
    )

    print("\nTotal Files Processed:", len(csv_files))

    print(
        "Successful Files:",
        (report_df["Status"] == "SUCCESS").sum()
    )

    print(
        "Files Requiring Review:",
        (report_df["Status"] != "SUCCESS").sum()
    )

    print("\nCleaning Report Saved:")

    print(REPORT_FILE)

    print("\nBackup Folder:")

    print(BACKUP_DIR)

    print("\nDATA CLEANING PROCESS COMPLETED!")

    print("=" * 65)


# ============================================================
# 6. EXECUTION
# ============================================================

if __name__ == "__main__":

    clean_all_datasets()