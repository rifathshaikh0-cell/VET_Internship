from google import genai


class WriterAgent:

    def __init__(
        self,
        api_key
    ):

        self.client = genai.Client(
            api_key=api_key
        )

        self.model = "gemini-3.6-flash"

    # ============================================================
    # PREPARE SELECTED DATA
    # ============================================================

    def prepare_dataset_data(
        self,
        datasets
    ):

        selected_data = {}

        print(
            "\n✓ Preparing selected data..."
        )

        for name, df in datasets.items():

            data = df.copy()

            # ----------------------------------------------------
            # Remove unwanted Excel columns
            # ----------------------------------------------------

            unwanted = [

                column

                for column in data.columns

                if str(column)
                .strip()
                .lower()
                .startswith(
                    "unnamed:"
                )
            ]

            if unwanted:

                data = data.drop(
                    columns=unwanted,
                    errors="ignore"
                )

            # ----------------------------------------------------
            # Replace NaN
            # ----------------------------------------------------

            data = data.fillna("")

            # ----------------------------------------------------
            # Convert records
            # ----------------------------------------------------

            records = (
                data.to_dict(
                    orient="records"
                )
            )

            selected_data[
                name
            ] = records

            print(
                f"  {name}: "
                f"{len(records)} records"
            )

        return selected_data

    # ============================================================
    # BUILD DATA TEXT
    # ============================================================

    def build_data_text(
        self,
        selected_data
    ):

        data_text = ""

        for dataset_name, records in (
            selected_data.items()
        ):

            data_text += (
                "\n\n"
                "==================================================\n"
                f"DATA SOURCE: {dataset_name}\n"
                "==================================================\n"
            )

            for record in records:

                data_text += (
                    str(record)
                    + "\n"
                )

        return data_text

    # ============================================================
    # BUILD SECTION TEXT
    # ============================================================

    def build_sections_text(
        self,
        plan
    ):

        sections_text = ""

        for section in plan.get(
            "sections",
            []
        ):

            sections_text += f"""

SECTION {section["section_number"]}

TITLE:
{section["title"]}

PURPOSE:
{section["purpose"]}

DATA SOURCES:
{", ".join(section["data_sources"])}

"""

        return sections_text

    # ============================================================
    # BUILD PROMPT
    # ============================================================

    def build_prompt(
        self,
        plan,
        selected_data
    ):

        data_text = (
            self.build_data_text(
                selected_data
            )
        )

        sections_text = (
            self.build_sections_text(
                plan
            )
        )

        prompt = f"""
You are an expert Goa travel writer.

Create one comprehensive and factual Goa travel guide.

Use ONLY the supplied information.

============================================================
BLOG TITLE
============================================================

{plan["title"]}

============================================================
BLOG STRUCTURE
============================================================

{sections_text}

============================================================
SELECTED INFORMATION
============================================================

{data_text}

============================================================
STRICT WRITING RULES
============================================================

1. Write every planned section.

2. Follow the exact section structure created by the Planner.

3. Use the supplied information as the factual source.

4. Never invent information.

5. Never invent:
   - prices
   - ratings
   - timings
   - distances
   - historical facts
   - transportation details
   - contact information
   - addresses
   - event dates
   - hotel facilities
   - restaurant information

6. If information is not present in the supplied data,
   simply omit it.

7. Use exact names from the supplied data.

8. Do not change place names.

9. Do not change restaurant names.

10. Do not change accommodation names.

11. Do not change event names.

12. Do not change activity names.

13. Do not combine two different places into one place.

14. Do not merge unrelated records.

15. Avoid repeating the same attraction multiple times.

16. Use ratings and popularity scores only when supplied.

17. Do not treat popularity scores and user ratings
    as the same metric.

18. Do not mention:
    - CSV
    - datasets
    - agents
    - prompts
    - APIs
    - Gemini
    - Hugging Face
    - artificial intelligence
    - data selection
    - internal processing

19. Do not explain how the blog was generated.

20. Use Markdown headings.

21. Use subheadings where useful.

22. Use bullet points for practical information.

23. Use tables only when the supplied information
    supports a useful comparison.

24. Keep the article natural and readable.

25. Prioritize factual accuracy over creativity.

26. Do not add information just to make the article longer.

27. Do not create fake quotations.

28. Do not create fake statistics.

29. Do not claim that an attraction is open unless
    the supplied data supports it.

30. Do not claim an event is upcoming unless
    the supplied date supports it.

31. If multiple records contain conflicting information,
    do not silently invent a resolution.

32. Prefer concise factual descriptions over repetitive
    marketing language.

33. Produce ONE complete travel guide.

============================================================
OUTPUT
============================================================

Return ONLY the final Markdown article.

Start with:

# {plan["title"]}
"""

        return prompt

    # ============================================================
    # GENERATE BLOG FROM A PRE-BUILT PROMPT
    # ============================================================

    def write_blog_from_prompt(self, prompt, max_retries=4):

        print(
            "\nStarting Writer Agent..."
        )

        print(
            "✓ Sending final prompt to Writer..."
        )

        import time

        for attempt in range(1, max_retries + 1):

            try:

                response = (
                    self.client.models.generate_content(
                        model=self.model,
                        contents=prompt
                    )
                )

                blog = response.text.strip()

                if not blog:
                    raise ValueError(
                        "Gemini returned an empty response."
                    )

                print(
                    "✓ Complete blog generated successfully."
                )

                return blog

            except Exception as e:

                error_text = str(e)

                is_rate_limit = (
                        "429" in error_text
                        or "RESOURCE_EXHAUSTED" in error_text
                )

                if is_rate_limit and attempt < max_retries:
                    wait_seconds = 20 * attempt

                    print(
                        f"⚠ Rate limit hit (attempt "
                        f"{attempt}/{max_retries}). "
                        f"Waiting {wait_seconds}s before retrying..."
                    )

                    time.sleep(wait_seconds)

                    continue

                print(
                    f"✗ Writer Agent failed: "
                    f"{e}"
                )

                return None

    # ============================================================
    # GENERATE BLOG
    # ============================================================

    def write_blog(
        self,
        plan,
        datasets
    ):

        selected_data = (
            self.prepare_dataset_data(
                datasets
            )
        )

        prompt = self.build_prompt(
            plan,
            selected_data
        )

        print(
            "\nStarting Writer Agent..."
        )

        print(
            "✓ Sending selected data to Writer..."
        )

        try:

            response = (
                self.client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )
            )

            blog = response.text.strip()

            if not blog:

                raise ValueError(
                    "Gemini returned an empty response."
                )

            print(
                "✓ Complete blog generated successfully."
            )

            return blog

        except Exception as e:

            print(
                f"✗ Writer Agent failed: "
                f"{e}"
            )

            return None