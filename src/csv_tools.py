"""
CSV reading utilities.

These functions read travel CSV files, handle common encodings,
clean the data, convert CSV rows into structured records,
and support reading multiple CSV files from a data directory.
"""

from __future__ import annotations

import json
import os
from typing import Any

import pandas as pd

try:
    from crewai.tools import BaseTool
    from pydantic import BaseModel, Field

    _CREWAI_AVAILABLE = True

except ImportError:
    _CREWAI_AVAILABLE = False


# ============================================================
# CSV LOADING
# ============================================================

def load_csv(path: str) -> pd.DataFrame:
    """
    Load a CSV file using multiple encoding fallbacks.

    Tries:
    1. utf-8
    2. utf-8-sig
    3. cp1252
    4. latin-1
    """

    if not os.path.exists(path):
        raise FileNotFoundError(
            f"CSV file not found: {path}"
        )

    encodings = [
        "utf-8",
        "utf-8-sig",
        "cp1252",
        "latin-1",
    ]

    df = None
    last_error = None

    for encoding in encodings:

        try:
            df = pd.read_csv(
                path,
                encoding=encoding,
            )

            print(
                f"CSV loaded successfully using encoding: {encoding}"
            )

            break

        except UnicodeDecodeError as exc:
            last_error = exc

        except Exception as exc:
            last_error = exc

    if df is None:

        raise ValueError(
            "Unable to read the CSV file using supported encodings. "
            f"Last error: {last_error}"
        )

    # --------------------------------------------------------
    # REMOVE COMPLETELY EMPTY ROWS AND COLUMNS
    # --------------------------------------------------------

    df = df.dropna(
        axis=0,
        how="all",
    )

    df = df.dropna(
        axis=1,
        how="all",
    )

    if df.empty:

        raise ValueError(
            f"CSV file '{path}' has no usable rows."
        )

    # --------------------------------------------------------
    # CLEAN COLUMN NAMES
    # --------------------------------------------------------

    df.columns = [
        str(column).strip()
        for column in df.columns
    ]

    # --------------------------------------------------------
    # CLEAN STRING CELLS
    # --------------------------------------------------------

    for column in df.select_dtypes(
        include="object"
    ).columns:

        df[column] = (
            df[column]
            .fillna("")
            .astype(str)
            .str.strip()
        )

        # Convert empty strings back to NA
        df[column] = df[column].replace(
            {
                "": pd.NA,
                "nan": pd.NA,
                "None": pd.NA,
                "null": pd.NA,
            }
        )

    return df


# ============================================================
# LOAD ALL CSV FILES FROM A DIRECTORY
# ============================================================

def load_all_csvs(
    data_dir: str,
) -> dict[str, pd.DataFrame]:
    """
    Load every CSV file from the given directory.

    Returns:
        Dictionary where:
        key = CSV filename
        value = loaded DataFrame
    """

    if not os.path.isdir(data_dir):

        raise NotADirectoryError(
            f"Data directory not found: {data_dir}"
        )

    csv_files = sorted(
        [
            filename
            for filename in os.listdir(data_dir)
            if filename.lower().endswith(".csv")
        ]
    )

    if not csv_files:

        raise FileNotFoundError(
            f"No CSV files found in: {data_dir}"
        )

    datasets = {}

    for filename in csv_files:

        file_path = os.path.join(
            data_dir,
            filename,
        )

        print(
            f"\nLoading: {filename}"
        )

        datasets[filename] = load_csv(
            file_path
        )

    return datasets


# ============================================================
# DATAFRAME TO RECORDS
# ============================================================

def csv_to_records(
    df: pd.DataFrame,
) -> list[dict[str, Any]]:
    """
    Convert the DataFrame into a list of dictionaries.

    Each dictionary represents one CSV row.

    Empty values and NaN values are removed.
    """

    records = []

    for _, row in df.iterrows():

        record = {}

        for key, value in row.to_dict().items():

            if pd.isna(value):
                continue

            value_str = str(value).strip()

            if not value_str:
                continue

            if value_str.lower() in {
                "nan",
                "none",
                "null",
            }:
                continue

            record[key] = value

        if record:
            records.append(record)

    return records


# ============================================================
# CSV SUMMARY FOR LLM
# ============================================================

def summarize_csv_for_llm(
    df: pd.DataFrame,
    max_rows: int | None = None,
) -> str:
    """
    Produce a structured text representation of one CSV.

    Includes:
    - All column names
    - Total number of rows
    - Every row
    - Every available field
    """

    records = csv_to_records(df)

    if max_rows is not None:

        records = records[:max_rows]

    lines = [
        f"Columns detected: {', '.join(df.columns)}",
        f"Total rows: {len(records)}",
        "",
    ]

    for index, record in enumerate(
        records,
        start=1,
    ):

        lines.append(
            f"Row {index}:"
        )

        for key, value in record.items():

            lines.append(
                f"  - {key}: {value}"
            )

        lines.append("")

    return "\n".join(lines)


# ============================================================
# ALL CSV FILES SUMMARY FOR LLM
# ============================================================

def summarize_all_csvs_for_llm(
    data_dir: str,
    max_rows_per_file: int | None = None,
) -> str:
    """
    Read all CSV files from the data directory and create
    one structured text summary.

    Each CSV is clearly separated and labeled with its
    source filename.
    """

    datasets = load_all_csvs(
        data_dir
    )

    sections = []

    for filename, df in datasets.items():

        sections.append(
            "=" * 60
        )

        sections.append(
            f"DATA SOURCE: {filename}"
        )

        sections.append(
            "=" * 60
        )

        summary = summarize_csv_for_llm(
            df,
            max_rows=max_rows_per_file,
        )

        sections.append(
            summary
        )

        sections.append("")

    return "\n".join(
        sections
    )


# ============================================================
# CSV TO JSON
# ============================================================

def csv_summary_json(
    df: pd.DataFrame,
) -> str:
    """
    Convert one CSV DataFrame into JSON.
    """

    return json.dumps(
        {
            "columns": list(df.columns),
            "rows": csv_to_records(df),
        },
        ensure_ascii=False,
        indent=2,
        default=str,
    )


# ============================================================
# ALL CSV FILES TO JSON
# ============================================================

def all_csvs_summary_json(
    data_dir: str,
) -> str:
    """
    Convert all CSV files in the data directory
    into one structured JSON string.
    """

    datasets = load_all_csvs(
        data_dir
    )

    result = {}

    for filename, df in datasets.items():

        result[filename] = {
            "columns": list(df.columns),
            "rows": csv_to_records(df),
        }

    return json.dumps(
        result,
        ensure_ascii=False,
        indent=2,
        default=str,
    )


# ============================================================
# CREWAI SINGLE CSV READER TOOL
# ============================================================

if _CREWAI_AVAILABLE:

    class CSVReaderInput(BaseModel):

        csv_path: str = Field(
            ...,
            description=(
                "Path to a CSV file containing travel "
                "information."
            ),
        )


    class CSVReaderTool(BaseTool):

        name: str = "csv_reader_tool"

        description: str = (
            "Reads a travel CSV file and returns all column "
            "names and every row as structured text. "
            "Use the CSV data as the source of truth and "
            "do not invent facts."
        )

        args_schema: type[BaseModel] = CSVReaderInput


        def _run(
            self,
            csv_path: str,
        ) -> str:

            df = load_csv(
                csv_path
            )

            return summarize_csv_for_llm(
                df
            )


# ============================================================
# CREWAI MULTI CSV READER TOOL
# ============================================================

if _CREWAI_AVAILABLE:

    class MultiCSVReaderInput(BaseModel):

        data_dir: str = Field(
            ...,
            description=(
                "Path to the directory containing all "
                "travel CSV files."
            ),
        )


    class MultiCSVReaderTool(BaseTool):

        name: str = "multi_csv_reader_tool"

        description: str = (
            "Reads all travel CSV files from a directory. "
            "Each dataset is clearly labeled with its source "
            "filename. Use this information as the source of "
            "truth and do not invent facts."
        )

        args_schema: type[BaseModel] = MultiCSVReaderInput


        def _run(
            self,
            data_dir: str,
        ) -> str:

            return summarize_all_csvs_for_llm(
                data_dir
            )