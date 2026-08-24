from __future__ import annotations

import pandas as pd
from dataclasses import dataclass, field


@dataclass
class CSVData:
    columns: list[str]
    row_count: int
    records: list[dict] = field(default_factory=list)
    raw_text_block: str = ""


def read_csv_data(csv_path: str) -> CSVData:

    print(f"[Pandas] Reading: {csv_path}")

    try:
        df = pd.read_csv(
            csv_path,
            encoding="latin1"
        )
    except Exception:
        df = pd.read_csv(
            csv_path,
            encoding="utf-8",
            encoding_errors="ignore"
        )

    if df.empty:
        raise ValueError(
            f"CSV is empty: {csv_path}"
        )

    # Clean column names
    df.columns = [
        str(column).strip()
        for column in df.columns
    ]

    # Remove completely empty rows
    df = df.dropna(how="all")

    # Replace NaN
    df = df.fillna("")

    # Remove unnamed columns
    df = df.loc[
        :,
        [
            column
            for column in df.columns
            if not str(column).lower().startswith("unnamed:")
        ]
    ]

    records = df.to_dict(
        orient="records"
    )

    raw_text_block = _build_text_block(
        df
    )

    return CSVData(
        columns=list(df.columns),
        row_count=len(df),
        records=records,
        raw_text_block=raw_text_block
    )


def _build_text_block(
    df: pd.DataFrame
) -> str:

    lines = []

    for index, row in df.iterrows():

        parts = []

        for column in df.columns:

            value = str(
                row[column]
            ).strip()

            if value:
                parts.append(
                    f"{column}: {value}"
                )

        lines.append(
            f"Row {index + 1} -> "
            + " | ".join(parts)
        )

    return "\n".join(lines)