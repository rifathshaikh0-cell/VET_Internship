import re
import numpy as np
import pandas as pd

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class DataSelectorAgent:

    def __init__(
        self,
        default_limit=50,
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    ):

        self.default_limit = default_limit

        print(
            "\nLoading Hugging Face embedding model..."
        )

        self.model = SentenceTransformer(
            model_name
        )

        print(
            "✓ Hugging Face embedding model loaded."
        )

    # ============================================================
    # CLEAN DATASET
    # ============================================================

    def clean_dataset(self, df):

        data = df.copy()

        # Remove completely empty rows

        data = data.dropna(
            how="all"
        )

        # Remove completely empty columns

        data = data.dropna(
            axis=1,
            how="all"
        )

        # Remove Excel-generated columns

        unwanted_columns = []

        for column in data.columns:

            column_name = str(
                column
            ).strip().lower()

            if column_name.startswith(
                "unnamed:"
            ):

                unwanted_columns.append(
                    column
                )

        if unwanted_columns:

            data = data.drop(
                columns=unwanted_columns,
                errors="ignore"
            )

        # Clean column names

        data.columns = [
            str(column).strip()
            for column in data.columns
        ]

        # Replace missing values

        data = data.fillna("")

        return data

    # ============================================================
    # FIND SCORE COLUMN
    # ============================================================

    def find_score_column(self, df):

        possible_columns = [

            "Popularity Score",
            "popularity_score",
            "popularity score",
            "popularity",
            "popularity between 0-10",

            "User rating",
            "user_rating",
            "user rating",

            "Star ratings",
            "star_rating",
            "star rating",

            "rating"
        ]

        column_map = {}

        for column in df.columns:

            column_map[
                str(column).strip().lower()
            ] = column

        for possible in possible_columns:

            key = possible.lower()

            if key in column_map:

                return column_map[key]

        return None

    # ============================================================
    # CALCULATE NORMALIZED QUALITY SCORE
    # ============================================================

    def calculate_quality_score(self, df):

        score_column = self.find_score_column(
            df
        )

        if score_column is None:

            return np.zeros(
                len(df)
            )

        scores = pd.to_numeric(
            df[score_column],
            errors="coerce"
        )

        scores = scores.fillna(
            scores.median()
            if not scores.dropna().empty
            else 0
        )

        if scores.max() == scores.min():

            return np.ones(
                len(df)
            ) * 0.5

        normalized = (
            scores - scores.min()
        ) / (
            scores.max() - scores.min()
        )

        return normalized.to_numpy()

    # ============================================================
    # FIND DIVERSITY COLUMN
    # ============================================================

    def find_diversity_column(self, df):

        possible_columns = [

            "category",
            "Category",

            "sub_category",
            "Sub category",

            "taluka",
            "Taluka",

            "district",
            "District"
        ]

        for column in possible_columns:

            if column in df.columns:

                return column

        return None

    # ============================================================
    # RECORD → SEARCHABLE TEXT
    # ============================================================

    def record_to_text(
        self,
        record
    ):

        important_fields = [

            "place_name",
            "event_name",
            "activity_name",
            "Name",

            "category",
            "Category",

            "sub_category",
            "Sub category",

            "description",
            "Description",

            "historical_info",

            "activities",

            "review_summary",

            "location",
            "Address",

            "village",
            "Village",

            "taluka",
            "Taluka",

            "district",
            "District",

            "suitable_for",
            "group_type",

            "highlights",

            "popular dishes",
            "Popular dishes",

            "Cuisine types",
            "Restaurant type",

            "amenities",
            "Amenities",

            "best_for",

            "nearby_attractions",

            "transport_availability",
            "local_transport_options"
        ]

        parts = []

        for field in important_fields:

            if field in record:

                value = str(
                    record[field]
                ).strip()

                if value:

                    parts.append(
                        f"{field}: {value}"
                    )

        # If no important fields matched,
        # use all fields.

        if not parts:

            for key, value in record.items():

                value = str(
                    value
                ).strip()

                if value:

                    parts.append(
                        f"{key}: {value}"
                    )

        return " | ".join(
            parts
        )

    # ============================================================
    # CREATE SECTION QUERY
    # ============================================================

    def create_section_query(
        self,
        section
    ):

        title = section.get(
            "title",
            ""
        )

        purpose = section.get(
            "purpose",
            ""
        )

        return (
            f"Goa travel information. "
            f"Section: {title}. "
            f"Purpose: {purpose}. "
            f"Find the most relevant tourist information "
            f"for this section."
        )

    # ============================================================
    # GET DATASET LIMIT
    # ============================================================

    def get_limit(
        self,
        dataset_name
    ):

        name = dataset_name.lower()

        if "places" in name:
            return 80

        if "activities" in name:
            return 60

        if "reviews" in name:
            return 60

        if "events" in name:
            return 50

        if "food" in name:
            return 50

        if "stay" in name:
            return 50

        if "travel" in name:
            return 60

        return self.default_limit

    # ============================================================
    # SEMANTIC RANKING
    # ============================================================

    def semantic_rank(
        self,
        df,
        query
    ):

        if df.empty:

            return df

        records = (
            df.to_dict(
                orient="records"
            )
        )

        texts = [
            self.record_to_text(
                record
            )
            for record in records
        ]

        # --------------------------------------------------------
        # Create embeddings for records
        # --------------------------------------------------------

        record_embeddings = (
            self.model.encode(
                texts,
                show_progress_bar=False,
                normalize_embeddings=True
            )
        )

        # --------------------------------------------------------
        # Create embedding for planner query
        # --------------------------------------------------------

        query_embedding = (
            self.model.encode(
                [query],
                show_progress_bar=False,
                normalize_embeddings=True
            )
        )

        # --------------------------------------------------------
        # Similarity
        # --------------------------------------------------------

        similarities = cosine_similarity(
            query_embedding,
            record_embeddings
        )[0]

        result = df.copy()

        result[
            "_semantic_score"
        ] = similarities

        # --------------------------------------------------------
        # Quality / popularity
        # --------------------------------------------------------

        quality_scores = (
            self.calculate_quality_score(
                result
            )
        )

        result[
            "_quality_score"
        ] = quality_scores

        # --------------------------------------------------------
        # Final score
        #
        # Semantic relevance is the most important factor.
        # Quality is secondary.
        # --------------------------------------------------------

        result[
            "_final_score"
        ] = (
            result["_semantic_score"] * 0.80
            +
            result["_quality_score"] * 0.20
        )

        result = result.sort_values(
            "_final_score",
            ascending=False
        )

        return result

    # ============================================================
    # DIVERSITY SELECTION
    # ============================================================

    def select_diverse_records(
        self,
        df,
        limit
    ):

        if len(df) <= limit:

            return df.copy()

        diversity_column = (
            self.find_diversity_column(
                df
            )
        )

        # --------------------------------------------------------
        # No diversity column
        # --------------------------------------------------------

        if diversity_column is None:

            return (
                df.head(limit)
                .copy()
            )

        selected_indices = []

        # NOTE: sort=False is required here. df is already sorted by
        # relevance (_final_score) before this function runs. Without
        # sort=False, groupby() re-sorts groups ALPHABETICALLY by
        # category name, which breaks the "take the best record from
        # each category first" logic below — categories that sort
        # late alphabetically (e.g. "Waterfall", "Waterfalls",
        # "Wildlife") can get starved out entirely once `limit` is
        # reached, even if they were the most relevant results.
        groups = (
            df.groupby(
                diversity_column,
                dropna=False,
                sort=False
            )
        )

        # --------------------------------------------------------
        # First pass:
        # take relevant records from every group
        # --------------------------------------------------------

        for _, group in groups:

            if len(
                selected_indices
            ) >= limit:

                break

            selected_indices.append(
                group.index[0]
            )

        # --------------------------------------------------------
        # Second pass:
        # fill remaining positions with
        # highest relevance
        # --------------------------------------------------------

        remaining = df[
            ~df.index.isin(
                selected_indices
            )
        ]

        remaining_slots = (
            limit
            -
            len(selected_indices)
        )

        if remaining_slots > 0:

            extra = (
                remaining.head(
                    remaining_slots
                ).index.tolist()
            )

            selected_indices.extend(
                extra
            )

        selected = df.loc[
            selected_indices
        ].copy()

        return selected

    # ============================================================
    # PROCESS ONE DATASET FOR ONE SECTION
    # ============================================================

    def process_dataset_for_section(
        self,
        dataset_name,
        df,
        section,
        limit
    ):

        print(
            f"\nProcessing: {dataset_name}"
        )

        original_rows = len(
            df
        )

        data = self.clean_dataset(
            df
        )

        query = self.create_section_query(
            section
        )

        print(
            f"  Query: {query[:150]}..."
        )

        ranked = self.semantic_rank(
            data,
            query
        )

        selected = (
            self.select_diverse_records(
                ranked,
                limit
            )
        )

        # --------------------------------------------------------
        # Remove internal scoring columns
        # --------------------------------------------------------

        internal_columns = [
            "_semantic_score",
            "_quality_score",
            "_final_score"
        ]

        selected = selected.drop(
            columns=internal_columns,
            errors="ignore"
        )

        print(
            f"  Original rows: "
            f"{original_rows}"
        )

        print(
            f"  Clean columns: "
            f"{len(data.columns)}"
        )

        print(
            f"  Selected rows: "
            f"{len(selected)}"
        )

        return selected

    # ============================================================
    # SELECT DATASETS REQUIRED BY PLANNER
    # ============================================================

    def select_for_plan(
        self,
        datasets,
        plan
    ):

        print("\n")
        print("=" * 60)
        print("DATA SELECTION AGENT")
        print("=" * 60)

        print(
            "\nUsing Hugging Face semantic embeddings..."
        )

        # --------------------------------------------------------
        # Store records selected for each dataset
        # --------------------------------------------------------

        selected_by_dataset = {}

        # --------------------------------------------------------
        # Process every Planner section
        # --------------------------------------------------------

        for section in plan.get(
            "sections",
            []
        ):

            section_number = section.get(
                "section_number",
                "?"
            )

            section_title = section.get(
                "title",
                ""
            )

            print("\n")
            print(
                "-" * 60
            )

            print(
                f"SECTION {section_number}: "
                f"{section_title}"
            )

            sources = section.get(
                "data_sources",
                []
            )

            for dataset_name in sources:

                if dataset_name not in datasets:

                    print(
                        f"⚠ Dataset not found: "
                        f"{dataset_name}"
                    )

                    continue

                df = datasets[
                    dataset_name
                ]

                limit = self.get_limit(
                    dataset_name
                )

                selected = (
                    self.process_dataset_for_section(
                        dataset_name,
                        df,
                        section,
                        limit
                    )
                )

                # ------------------------------------------------
                # Merge with previous selections from other
                # sections
                # ------------------------------------------------

                if dataset_name not in (
                    selected_by_dataset
                ):

                    selected_by_dataset[
                        dataset_name
                    ] = selected

                else:

                    combined = pd.concat(
                        [
                            selected_by_dataset[
                                dataset_name
                            ],
                            selected
                        ],
                        ignore_index=True
                    )

                    # --------------------------------------------
                    # Remove duplicates
                    # --------------------------------------------

                    combined = (
                        combined.drop_duplicates()
                    )

                    # --------------------------------------------
                    # Re-rank merged data using generic
                    # relevance / quality
                    # --------------------------------------------

                    if len(combined) > limit:

                        combined = (
                            combined.head(
                                limit
                            )
                        )

                    selected_by_dataset[
                        dataset_name
                    ] = combined

        # ========================================================
        # SUMMARY
        # ========================================================

        print("\n")
        print("=" * 60)
        print("SELECTION SUMMARY")
        print("=" * 60)

        total_records = 0

        for name, df in (
            selected_by_dataset.items()
        ):

            print(
                f"{name}: "
                f"{len(df)} records"
            )

            total_records += len(
                df
            )

        print(
            f"\n✓ Total selected records: "
            f"{total_records}"
        )

        return selected_by_dataset