import os
import pandas as pd


class CSVReaderAgent:

    def __init__(self, data_folder):
        self.data_folder = data_folder

    # ============================================================
    # READ ONE CSV WITH MULTIPLE ENCODINGS
    # ============================================================

    def _read_csv(self, filepath):

        encodings = [
            "utf-8",
            "utf-8-sig",
            "cp1252",
            "latin1"
        ]

        last_error = None

        for encoding in encodings:

            try:

                df = pd.read_csv(
                    filepath,
                    encoding=encoding,
                    low_memory=False
                )

                print(
                    f"✓ Loaded: {os.path.basename(filepath)} "
                    f"| Encoding: {encoding}"
                )

                print(
                    f"  Rows: {len(df)}"
                )

                print(
                    f"  Columns: {list(df.columns)}"
                )

                return df

            except (
                UnicodeDecodeError,
                UnicodeError
            ) as e:

                last_error = e
                continue

            except Exception as e:

                print(
                    f"✗ Error reading "
                    f"{os.path.basename(filepath)}: {e}"
                )

                return None

        print(
            f"✗ Could not decode "
            f"{os.path.basename(filepath)}"
        )

        print(
            f"  Last error: {last_error}"
        )

        return None

    # ============================================================
    # LOAD ALL CSV FILES
    # ============================================================

    def load_all_csvs(self):

        datasets = {}

        if not os.path.exists(self.data_folder):

            print(
                f"✗ Data folder does not exist: "
                f"{self.data_folder}"
            )

            return datasets

        csv_files = [
            filename
            for filename in os.listdir(
                self.data_folder
            )
            if filename.lower().endswith(".csv")
        ]

        if not csv_files:

            print("✗ No CSV files found.")

            return datasets

        for filename in sorted(csv_files):

            filepath = os.path.join(
                self.data_folder,
                filename
            )

            df = self._read_csv(
                filepath
            )

            if df is not None:

                dataset_name = os.path.splitext(
                    filename
                )[0]

                datasets[
                    dataset_name
                ] = df

        print(
            "\n✓ CSV Reader completed."
        )

        print(
            f"✓ Total datasets loaded: "
            f"{len(datasets)}"
        )

        return datasets