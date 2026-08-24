import os
import glob
import pandas as pd


class CSVReaderAgent:

    def __init__(self):
        self.datasets = {}

    def _read_csv_safely(self, file_path):

        encodings = [
            "utf-8",
            "cp1252",
            "latin1"
        ]

        last_error = None

        for encoding in encodings:

            try:

                df = pd.read_csv(
                    file_path,
                    encoding=encoding
                )

                print(
                    f"  Encoding used: {encoding}"
                )

                return df

            except UnicodeDecodeError as error:

                last_error = error

        raise last_error

    def read_folder(self, folder_path):

        csv_files = glob.glob(
            os.path.join(
                folder_path,
                "*.csv"
            )
        )

        if not csv_files:

            raise FileNotFoundError(
                f"No CSV files found in: {folder_path}"
            )

        print("\nReading CSV files...\n")

        for file_path in csv_files:

            filename = os.path.basename(
                file_path
            )

            category = os.path.splitext(
                filename
            )[0]

            try:

                df = self._read_csv_safely(
                    file_path
                )

                # Remove empty rows
                df = df.dropna(
                    how="all"
                )

                # Remove empty columns
                df = df.dropna(
                    axis=1,
                    how="all"
                )

                # Remove unwanted Excel columns
                df = df.loc[
                    :,
                    ~df.columns.astype(str)
                    .str.startswith("Unnamed:")
                ]

                # Clean column names
                df.columns = [
                    str(column).strip()
                    for column in df.columns
                ]

                self.datasets[category] = df

                print(
                    f"✓ Loaded: {filename}"
                )

                print(
                    f"  Rows: {len(df)}"
                )

                print(
                    f"  Columns: {len(df.columns)}"
                )

                print(
                    f"  Fields: {list(df.columns)}"
                )

                print()

            except Exception as error:

                print(
                    f"✗ Error reading {filename}"
                )

                print(
                    f"  Reason: {error}"
                )

        return self.datasets

    def get_category_summary(self):

        summaries = {}

        for category, df in self.datasets.items():

            summaries[category] = {
                "rows": len(df),
                "columns": list(df.columns)
            }

        return summaries