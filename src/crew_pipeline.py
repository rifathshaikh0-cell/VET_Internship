"""
Local Multi-CSV Goa Travel Blog Generator

Pipeline:

CSV Files
    ↓
Python reads each CSV
    ↓
Each row becomes a blog entry
    ↓
Main name is highlighted
    ↓
All remaining details are combined into paragraphs
    ↓
Separate DOCX for each CSV
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from .csv_tools import load_csv

from .docx_formatter import (
    parse_markdown_blog,
    save_blog_as_docx,
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def clean_value(value: Any) -> str:
    """Convert a CSV value into clean text."""

    if pd.isna(value):
        return ""

    text = str(value).strip()

    if text.lower() in {
        "",
        "nan",
        "none",
        "null",
        "n/a",
    }:
        return ""

    return text


def get_value(
    row: pd.Series,
    possible_columns: list[str],
) -> str:
    """Get a value by checking possible column names."""

    normalized_columns = {
        str(column).strip().lower(): column
        for column in row.index
    }

    for name in possible_columns:

        key = name.strip().lower()

        if key in normalized_columns:

            value = clean_value(
                row[normalized_columns[key]]
            )

            if value:
                return value

    return ""


def get_row_title(
    row: pd.Series,
    fallback: str,
) -> str:
    """Find the main name of the row."""

    possible_names = [
        "name",
        "place_name",
        "place name",
        "title",
        "stay_name",
        "stay name",
        "hotel_name",
        "hotel name",
        "resort_name",
        "resort name",
        "activity_name",
        "activity name",
        "event_name",
        "event name",
        "food_name",
        "food name",
        "restaurant_name",
        "restaurant name",
        "cafe_name",
        "cafe name",
        "route_name",
        "route name",
    ]

    title = get_value(
        row,
        possible_names,
    )

    return title if title else fallback


# ============================================================
# LOAD ALL CSV FILES
# ============================================================

def load_all_datasets(
    data_dir: str,
) -> dict[str, pd.DataFrame]:

    data_path = Path(data_dir)

    if not data_path.exists():

        raise FileNotFoundError(
            f"Data directory not found: {data_dir}"
        )

    csv_files = sorted(
        data_path.glob("*.csv")
    )

    if not csv_files:

        raise FileNotFoundError(
            f"No CSV files found in: {data_dir}"
        )

    datasets: dict[str, pd.DataFrame] = {}

    print(
        f"\nCSV files detected: {len(csv_files)}"
    )

    for csv_file in csv_files:

        print(
            f"\nLoading: {csv_file.name}"
        )

        try:

            df = load_csv(
                str(csv_file)
            )

            datasets[csv_file.name] = df

            print(
                f"Rows loaded: {len(df)}"
            )

        except Exception as exc:

            print(
                f"Could not load {csv_file.name}"
            )

            print(
                f"Reason: {exc}"
            )

    return datasets


# ============================================================
# DATASET INFORMATION
# ============================================================

def get_dataset_info(
    filename: str,
) -> tuple[str, str, str]:

    name = filename.lower()

    if "activity" in name:

        return (
            "Goa Activities Blog",
            "Activities Info",
            "Activity",
        )

    if "place" in name:

        return (
            "Goa Places Blog",
            "Places Info",
            "Place",
        )

    if "stay" in name:

        return (
            "Goa Stays Blog",
            "Stay Info",
            "Stay",
        )

    if "food" in name:

        return (
            "Goa Food Blog",
            "Food Info",
            "Food Place",
        )

    if "event" in name:

        return (
            "Goa Events Blog",
            "Events Info",
            "Event",
        )

    if "review" in name:

        return (
            "Goa Travel Reviews",
            "Traveller Reviews",
            "Review",
        )

    if "route" in name or "travel" in name:

        return (
            "Goa Travel Routes Blog",
            "Travel Routes",
            "Travel Route",
        )

    clean_name = (
        Path(filename)
        .stem
        .replace("_", " ")
        .title()
    )

    return (
        clean_name,
        clean_name,
        "Entry",
    )


# ============================================================
# CREATE NATURAL BLOG PARAGRAPHS
# ============================================================

def create_natural_paragraphs(
    row: pd.Series,
    title: str,
) -> list[str]:
    """
    Convert ALL row details into natural paragraphs.

    Example:

    Paragraph 1:
    Description + category + location

    Paragraph 2:
    Suitable visitors + activities + difficulty + group details

    Paragraph 3:
    Duration + cost + timings + availability

    Paragraph 4:
    Remaining practical information
    """

    paragraphs: list[str] = []

    # ========================================================
    # DESCRIPTION
    # ========================================================

    description = get_value(
        row,
        [
            "description",
            "place_description",
            "activity_description",
            "stay_description",
            "food_description",
            "event_description",
            "route_description",
            "overview",
            "about",
            "details",
        ],
    )

    # ========================================================
    # CATEGORY AND LOCATION
    # ========================================================

    category = get_value(
        row,
        [
            "category",
            "type",
        ],
    )

    sub_category = get_value(
        row,
        [
            "sub_category",
            "sub category",
        ],
    )

    location = get_value(
        row,
        [
            "location",
            "address",
            "area",
            "taluka",
            "village",
            "district",
            "venue",
        ],
    )

    # ========================================================
    # PARAGRAPH 1
    # Description + category + location
    # ========================================================

    first_parts = []

    if description:

        first_parts.append(
            description.rstrip(".")
        )

    else:

        first_parts.append(
            f"{title} is an experience included "
            f"in the available Goa travel information"
        )

    if category:

        first_parts.append(
            f"It belongs to the {category} category"
        )

    if sub_category:

        first_parts.append(
            f"with a focus on {sub_category}"
        )

    if location:

        first_parts.append(
            f"It is located in {location}"
        )

    if first_parts:

        paragraphs.append(
            ". ".join(first_parts) + "."
        )


    # ========================================================
    # VISITOR AND EXPERIENCE INFORMATION
    # ========================================================

    suitable_for = get_value(
        row,
        [
            "suitable_for",
            "suitable for",
            "recommended_visitors",
            "recommended visitors",
        ],
    )

    activities = get_value(
        row,
        [
            "activities",
            "activity",
            "things_to_do",
            "things to do",
        ],
    )

    difficulty = get_value(
        row,
        [
            "difficulty_level",
            "difficulty level",
            "difficulty",
        ],
    )

    group_type = get_value(
        row,
        [
            "group_type",
            "group type",
        ],
    )

    minimum_members = get_value(
        row,
        [
            "minimum_members",
            "minimum members",
        ],
    )

    maximum_members = get_value(
        row,
        [
            "maximum_members",
            "maximum members",
        ],
    )

    # ========================================================
    # PARAGRAPH 2
    # ========================================================

    second_parts = []

    if suitable_for:

        second_parts.append(
            f"The experience is suitable for {suitable_for}"
        )

    if activities:

        second_parts.append(
            f"Visitors can enjoy {activities}"
        )

    if difficulty:

        second_parts.append(
            f"The difficulty level is {difficulty}"
        )

    if group_type:

        second_parts.append(
            f"It is designed for {group_type} participation"
        )

    if minimum_members or maximum_members:

        group_info = "Group participation"

        if minimum_members:

            group_info += (
                f" can start from {minimum_members} member(s)"
            )

        if maximum_members:

            if minimum_members:

                group_info += " and"

            group_info += (
                f" can accommodate up to "
                f"{maximum_members} member(s)"
            )

        second_parts.append(
            group_info
        )

    if second_parts:

        paragraphs.append(
            ". ".join(second_parts) + "."
        )


    # ========================================================
    # PRACTICAL INFORMATION
    # ========================================================

    duration = get_value(
        row,
        [
            "duration",
            "duration_hours",
            "duration hours",
        ],
    )

    cost = get_value(
        row,
        [
            "approximate_cost",
            "approximate cost",
            "cost",
            "price",
            "entry_fee",
            "entry fee",
        ],
    )

    currency = get_value(
        row,
        [
            "currency",
        ],
    )

    operating_days = get_value(
        row,
        [
            "operating_days",
            "operating days",
            "days",
        ],
    )

    opening_time = get_value(
        row,
        [
            "opening_time",
            "opening time",
        ],
    )

    closing_time = get_value(
        row,
        [
            "closing_time",
            "closing time",
        ],
    )

    best_time = get_value(
        row,
        [
            "best_time_to_visit",
            "best time to visit",
            "best_time",
        ],
    )

    # ========================================================
    # PARAGRAPH 3
    # ========================================================

    third_parts = []

    if duration:

        third_parts.append(
            f"The experience usually lasts around {duration}"
        )

    if cost:

        cost_text = (
            f"The approximate cost is {cost}"
        )

        if currency:
            cost_text += f" {currency}"

        third_parts.append(
            cost_text
        )

    if operating_days:

        third_parts.append(
            f"It is generally available on {operating_days}"
        )

    if opening_time and closing_time:

        third_parts.append(
            f"The usual operating time is from "
            f"{opening_time} to {closing_time}"
        )

    elif opening_time:

        third_parts.append(
            f"The opening time is {opening_time}"
        )

    if best_time:

        third_parts.append(
            f"The recommended time to visit is {best_time}"
        )

    if third_parts:

        paragraphs.append(
            ". ".join(third_parts) + "."
        )


    # ========================================================
    # FACILITIES AND ADDITIONAL INFORMATION
    # ========================================================

    equipment = get_value(
        row,
        [
            "equipment_provided",
            "equipment provided",
            "equipment",
        ],
    )

    safety = get_value(
        row,
        [
            "safety_equipment",
            "safety equipment",
            "safety",
        ],
    )

    instructor = get_value(
        row,
        [
            "instructor_available",
            "instructor available",
            "instructor",
        ],
    )

    booking = get_value(
        row,
        [
            "booking_required",
            "booking required",
            "booking",
        ],
    )

    parking = get_value(
        row,
        [
            "parking_available",
            "parking available",
            "parking",
        ],
    )

    accessibility = get_value(
        row,
        [
            "accessibility",
        ],
    )

    weather = get_value(
        row,
        [
            "weather_dependency",
            "weather dependency",
        ],
    )

    # ========================================================
    # PARAGRAPH 4
    # ========================================================

    fourth_parts = []

    if equipment:

        fourth_parts.append(
            f"Equipment such as {equipment} may be provided"
        )

    if safety:

        fourth_parts.append(
            f"Safety arrangements include {safety}"
        )

    if instructor:

        fourth_parts.append(
            f"Instructor availability is listed as {instructor}"
        )

    if booking:

        fourth_parts.append(
            f"Booking information is marked as {booking}"
        )

    if parking:

        fourth_parts.append(
            f"Parking availability is listed as {parking}"
        )

    if accessibility:

        fourth_parts.append(
            f"Accessibility information is recorded as {accessibility}"
        )

    if weather:

        fourth_parts.append(
            f"The experience has a weather dependency of {weather}"
        )

    if fourth_parts:

        paragraphs.append(
            ". ".join(fourth_parts) + "."
        )


    # ========================================================
    # REMAINING DETAILS
    # ========================================================

    used_columns = {

        # Names
        "name",
        "place_name",
        "place name",
        "title",
        "stay_name",
        "stay name",
        "hotel_name",
        "hotel name",
        "resort_name",
        "resort name",
        "activity_name",
        "activity name",
        "event_name",
        "event name",
        "food_name",
        "food name",
        "restaurant_name",
        "restaurant name",
        "cafe_name",
        "cafe name",
        "route_name",
        "route name",

        # Description
        "description",
        "place_description",
        "activity_description",
        "stay_description",
        "food_description",
        "event_description",
        "route_description",
        "overview",
        "about",
        "details",

        # Basic
        "category",
        "type",
        "sub_category",
        "sub category",
        "location",
        "address",
        "area",
        "taluka",
        "village",
        "district",
        "venue",

        # Experience
        "suitable_for",
        "suitable for",
        "recommended_visitors",
        "recommended visitors",
        "activities",
        "activity",
        "things_to_do",
        "things to do",
        "difficulty_level",
        "difficulty level",
        "difficulty",
        "group_type",
        "group type",
        "minimum_members",
        "minimum members",
        "maximum_members",
        "maximum members",

        # Practical
        "duration",
        "duration_hours",
        "duration hours",
        "approximate_cost",
        "approximate cost",
        "cost",
        "price",
        "entry_fee",
        "entry fee",
        "currency",
        "operating_days",
        "operating days",
        "days",
        "opening_time",
        "opening time",
        "closing_time",
        "closing time",
        "best_time_to_visit",
        "best time to visit",
        "best_time",

        # Facilities
        "equipment_provided",
        "equipment provided",
        "equipment",
        "safety_equipment",
        "safety equipment",
        "safety",
        "instructor_available",
        "instructor available",
        "instructor",
        "booking_required",
        "booking required",
        "booking",
        "parking_available",
        "parking available",
        "parking",
        "accessibility",
        "weather_dependency",
        "weather dependency",
    }

    remaining_details = []

    for column, value in row.items():

        column_name = (
            str(column)
            .strip()
            .lower()
        )

        if column_name in used_columns:
            continue

        value_text = clean_value(
            value
        )

        if not value_text:
            continue

        readable_name = (
            str(column)
            .replace("_", " ")
            .strip()
            .lower()
        )

        remaining_details.append(
            f"{readable_name} includes {value_text}"
        )

    # Put remaining details together in ONE paragraph
    if remaining_details:

        paragraphs.append(
            "Additional available information includes "
            + "; ".join(remaining_details)
            + "."
        )

    return paragraphs


# ============================================================
# CREATE BLOG FOR ONE CSV
# ============================================================

def create_dataset_blog(
    filename: str,
    df: pd.DataFrame,
) -> str:
    """
    Create one complete blog from one CSV.
    """

    (
        blog_title,
        section_title,
        fallback_name,
    ) = get_dataset_info(
        filename
    )

    lines = [
        f"# {blog_title}",
        "",
        f"## {section_title}",
        "",
    ]

    for index, row in df.iterrows():

        # ----------------------------------------------------
        # MAIN NAME
        # ----------------------------------------------------

        main_name = get_row_title(
            row,
            f"{fallback_name} {index + 1}",
        )

        # ONLY THIS IS A HEADING/HIGHLIGHTED
        lines.append(
            f"### {main_name}"
        )

        lines.append("")

        # ----------------------------------------------------
        # ALL OTHER DETAILS AS BLOG PARAGRAPHS
        # ----------------------------------------------------

        paragraphs = create_natural_paragraphs(
            row,
            main_name,
        )

        for paragraph in paragraphs:

            lines.append(
                paragraph
            )

            lines.append("")

    return "\n".join(
        lines
    )


# ============================================================
# CREATE DOCX
# ============================================================

def create_docx(
    markdown_blog: str,
    output_path: str,
) -> str:
    """
    Convert blog markdown into DOCX.
    """

    blog = parse_markdown_blog(
        markdown_blog
    )

    save_blog_as_docx(
        blog,
        output_path,
    )

    return output_path


# ============================================================
# MAIN PIPELINE
# ============================================================

def run_pipeline(
    data_dir: str = "data",
    output_dir: str = "outputs",
) -> list[str]:

    print(
        "\nStarting Local Multi-CSV Blog Pipeline..."
    )

    # Load CSV files
    datasets = load_all_datasets(
        data_dir
    )

    # Create output folder
    output_path = Path(
        output_dir
    )

    output_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    created_files = []

    # ========================================================
    # PROCESS EACH CSV SEPARATELY
    # ========================================================

    for filename, df in datasets.items():

        print(
            f"\nProcessing: {filename}"
        )

        # Create blog
        markdown_blog = create_dataset_blog(
            filename,
            df,
        )

        # Output file name
        output_file = (
            output_path
            / f"{Path(filename).stem}.docx"
        )

        # Create DOCX
        create_docx(
            markdown_blog,
            str(output_file),
        )

        created_files.append(
            str(output_file)
        )

        print(
            f"Created: {output_file}"
        )

    print(
        "\nPipeline completed successfully."
    )

    print(
        f"\nTotal DOCX files created: "
        f"{len(created_files)}"
    )

    return created_files


# ============================================================
# RUN PIPELINE
# ============================================================

if __name__ == "__main__":

    run_pipeline(
        data_dir="data",
        output_dir="outputs",
    )