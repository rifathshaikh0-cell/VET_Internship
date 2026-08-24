from __future__ import annotations

import os
import glob
import zipfile
import re

from csv_reader import read_csv_data
from blog_writer import generate_blog
from formatter import markdown_to_docx


# ============================================================
# PATHS
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)


ZIP_PATH = os.path.join(
    BASE_DIR,
    "Data",
    "caterory-wise.zip"
)


EXTRACT_DIR = os.path.join(
    BASE_DIR,
    "temp_data"
)


OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "output"
)


# ============================================================
# EXACT 7 FILES WE WANT
# ============================================================

FILE_MAPPING = {

    "activities_info":
        "activities_info_blog.docx",

    "events_info":
        "events_info_blog.docx",

    "food_info":
        "food_info_blog.docx",

    "places_info_clean":
        "places_info_clean_blog.docx",

    "reviews_clean":
        "reviews_clean_blog.docx",

    "stay_info":
        "stay_info_blog.docx",

    "travel_route_clean":
        "travel_route_clean_blog.docx",
}


# ============================================================
# EXTRACT ZIP
# ============================================================

def extract_zip():

    if not os.path.exists(ZIP_PATH):

        raise FileNotFoundError(
            f"""
ZIP FILE NOT FOUND

Expected location:
{ZIP_PATH}
"""
        )

    # Clear old extracted CSV files
    if os.path.exists(EXTRACT_DIR):

        for root, dirs, files in os.walk(
            EXTRACT_DIR,
            topdown=False
        ):

            for file in files:

                os.remove(
                    os.path.join(
                        root,
                        file
                    )
                )

            for directory in dirs:

                os.rmdir(
                    os.path.join(
                        root,
                        directory
                    )
                )

    os.makedirs(
        EXTRACT_DIR,
        exist_ok=True
    )

    print(
        "[ZIP] Extracting..."
    )

    with zipfile.ZipFile(
        ZIP_PATH,
        "r"
    ) as zip_file:

        zip_file.extractall(
            EXTRACT_DIR
        )

    print(
        "[ZIP] Extraction completed."
    )


# ============================================================
# NORMALIZE FILE NAME
# ============================================================

def normalize_filename(filename):

    # Remove .csv
    filename = os.path.splitext(
        filename
    )[0]

    # Convert lowercase
    filename = filename.lower()

    # Remove (1), (2), (3), etc.
    filename = re.sub(
        r"\s*\(\d+\)",
        "",
        filename
    )

    # Replace spaces with underscores
    filename = re.sub(
        r"\s+",
        "_",
        filename
    )

    # Replace hyphens with underscores
    filename = re.sub(
        r"-+",
        "_",
        filename
    )

    # Remove duplicate underscores
    filename = re.sub(
        r"_+",
        "_",
        filename
    )

    # Remove leading/trailing underscores
    filename = filename.strip(
        "_"
    )

    return filename


# ============================================================
# FIND CSV FILES
# ============================================================

def find_required_csvs():

    all_csv_files = glob.glob(
        os.path.join(
            EXTRACT_DIR,
            "**",
            "*.csv"
        ),
        recursive=True
    )

    print()
    print(
        f"[CSV] Total CSV files found: "
        f"{len(all_csv_files)}"
    )

    selected = {}

    for csv_path in all_csv_files:

        filename = os.path.basename(
            csv_path
        )

        normalized = normalize_filename(
            filename
        )

        print()
        print(
            f"[CHECK] {filename}"
        )

        print(
            f"        Normalized: {normalized}"
        )

        if normalized in FILE_MAPPING:

            selected[
                normalized
            ] = csv_path

            print(
                "        ✓ SELECTED"
            )

        else:

            print(
                "        - ignored"
            )

    return selected


# ============================================================
# CLEAN OUTPUT
# ============================================================

def clean_output():

    os.makedirs(
        OUTPUT_DIR,
        exist_ok=True
    )

    old_files = glob.glob(
        os.path.join(
            OUTPUT_DIR,
            "*.docx"
        )
    )

    for file in old_files:

        os.remove(
            file
        )

    print(
        "[OUTPUT] Old DOCX files removed."
    )


# ============================================================
# PROCESS ONE CSV
# ============================================================

def process_csv(
    category,
    csv_path
):

    print()
    print(
        "-" * 60
    )

    print(
        f"[PROCESSING] {category}"
    )

    print(
        f"[FILE] {os.path.basename(csv_path)}"
    )

    # --------------------------------------------------------
    # READ CSV
    # --------------------------------------------------------

    data = read_csv_data(
        csv_path
    )

    print(
        f"[Pandas] Rows: {data.row_count}"
    )

    print(
        f"[Pandas] Columns: {data.columns}"
    )

    # --------------------------------------------------------
    # GENERATE BLOG
    # --------------------------------------------------------

    print(
        "[Jinja2] Generating blog..."
    )

    blog_content = generate_blog(
        data,
        csv_path
    )

    # --------------------------------------------------------
    # OUTPUT FILE
    # --------------------------------------------------------

    output_filename = FILE_MAPPING[
        category
    ]

    output_path = os.path.join(
        OUTPUT_DIR,
        output_filename
    )

    # --------------------------------------------------------
    # CREATE DOCX
    # --------------------------------------------------------

    print(
        "[python-docx] Creating DOCX..."
    )

    markdown_to_docx(
        blog_content,
        output_path
    )

    print(
        f"[SUCCESS] {output_filename}"
    )

    return output_path


# ============================================================
# MAIN
# ============================================================

def run_pipeline():

    print()
    print(
        "=" * 65
    )

    print(
        "GOA CSV → JINJA2 → DOCX BLOG GENERATOR"
    )

    print(
        "=" * 65
    )

    # --------------------------------------------------------
    # STEP 1
    # --------------------------------------------------------

    print()
    print(
        "[1/4] Cleaning output..."
    )

    clean_output()

    # --------------------------------------------------------
    # STEP 2
    # --------------------------------------------------------

    print()
    print(
        "[2/4] Extracting ZIP..."
    )

    extract_zip()

    # --------------------------------------------------------
    # STEP 3
    # --------------------------------------------------------

    print()
    print(
        "[3/4] Finding required CSV files..."
    )

    csv_files = find_required_csvs()

    print()
    print(
        f"[FOUND] {len(csv_files)} / 7 required files"
    )

    # --------------------------------------------------------
    # CHECK ALL 7 FILES
    # --------------------------------------------------------

    missing = []

    for category in FILE_MAPPING:

        if category not in csv_files:

            missing.append(
                category
            )

    if missing:

        print()
        print(
            "[WARNING] Missing CSV files:"
        )

        for item in missing:

            print(
                f"  ✗ {item}"
            )

    # --------------------------------------------------------
    # STEP 4
    # --------------------------------------------------------

    print()
    print(
        "[4/4] Creating DOCX files..."
    )

    generated = []

    # Process in fixed order
    # including Stay

    for category in FILE_MAPPING:

        if category not in csv_files:

            print()
            print(
                f"[SKIP] {category} CSV not found."
            )

            continue

        try:

            result = process_csv(
                category,
                csv_files[category]
            )

            generated.append(
                result
            )

        except Exception as error:

            print()
            print(
                f"[ERROR] {category} failed!"
            )

            print(
                f"Reason: {error}"
            )

    # --------------------------------------------------------
    # FINAL
    # --------------------------------------------------------

    print()
    print(
        "=" * 65
    )

    print(
        "PIPELINE COMPLETED"
    )

    print(
        "=" * 65
    )

    print()
    print(
        "DOCX FILES CREATED:"
    )

    for file in generated:

        print(
            f"✓ {os.path.basename(file)}"
        )

    print()
    print(
        f"Total created: "
        f"{len(generated)} / 7"
    )

    print()
    print(
        "Output folder:"
    )

    print(
        OUTPUT_DIR
    )


# ============================================================
# START
# ============================================================

if __name__ == "__main__":

    run_pipeline()