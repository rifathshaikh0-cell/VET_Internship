import json
from google import genai


class ReviewAgent:

    def __init__(self, api_key):

        self.client = genai.Client(
            api_key=api_key
        )

        self.model = "gemini-3.6-flash"

    # ============================================================
    # REVIEW SELECTED DATA
    # ============================================================

    def review_data(self, planner_output, selected_data):

        # ------------------------------------------------------------
        # Convert any pandas DataFrames in selected_data into plain
        # JSON-serializable lists of dicts before building the prompt.
        # ------------------------------------------------------------

        serializable_data = {}

        for dataset_name, records in selected_data.items():

            if hasattr(records, "to_dict"):

                # It's a pandas DataFrame -> convert rows to a list of dicts
                serializable_data[dataset_name] = records.to_dict(
                    orient="records"
                )

            else:

                serializable_data[dataset_name] = records

        prompt = f"""
You are the Review Agent in an Agentic CSV Travel Blog Generator.

Your job is QUALITY CONTROL.

You must review the planner output and the data selected from CSV files
BEFORE the Writer Agent generates the blog.

IMPORTANT RULES:

1. Do NOT write the blog.
2. Do NOT invent facts.
3. Do NOT add information that is not present in the provided data.
4. Check whether the selected data actually supports the planned sections.
5. Check for duplicate or repeated records.
6. Check for conflicting information.
7. Check whether important sections have enough supporting data.
8. Identify missing information.
9. Identify suspicious or unsupported claims.
10. Return a clear review that another agent can use.

PLANNER OUTPUT:
{json.dumps(planner_output, indent=2, ensure_ascii=False)}

SELECTED DATA:
{json.dumps(serializable_data, indent=2, ensure_ascii=False, default=str)}

Return ONLY valid JSON in this exact structure:

{{
    "status": "PASS" or "NEEDS_CORRECTION",

    "summary": "Short explanation of the overall data quality",

    "issues": [
        {{
            "type": "DATA_MISMATCH",
            "section": "section name",
            "problem": "What is wrong",
            "severity": "LOW" or "MEDIUM" or "HIGH"
        }}
    ],

    "missing_information": [
        {{
            "section": "section name",
            "missing": "What information is missing"
        }}
    ],

    "duplicate_records": [
        {{
            "record": "record or place name",
            "reason": "Why it appears duplicated"
        }}
    ],

    "unsupported_claims": [
        {{
            "claim": "Claim that should not be made",
            "reason": "Why the data does not support it"
        }}
    ],

    "recommendations": [
        "Specific recommendation for the Writer Agent"
    ]
}}
"""

        try:

            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )

            text = response.text.strip()

            # Remove markdown JSON wrapper if Gemini returns one
            if text.startswith("```json"):
                text = text[7:]

            if text.startswith("```"):
                text = text[3:]

            if text.endswith("```"):
                text = text[:-3]

            text = text.strip()

            review = json.loads(text)

            return review

        except Exception as e:

            return {
                "status": "NEEDS_CORRECTION",
                "summary": "Review Agent failed to complete the review.",
                "issues": [
                    {
                        "type": "REVIEW_ERROR",
                        "section": "ALL",
                        "problem": str(e),
                        "severity": "HIGH"
                    }
                ],
                "missing_information": [],
                "duplicate_records": [],
                "unsupported_claims": [],
                "recommendations": [
                    "Do not proceed without reviewing the selected data."
                ]
            }

    # ============================================================
    # PRINT REVIEW
    # ============================================================

    def print_review(self, review):

        print("\n")
        print("=" * 70)
        print("REVIEW AGENT")
        print("=" * 70)

        print(f"\nStatus: {review.get('status', 'UNKNOWN')}")

        print(
            f"\nSummary:\n"
            f"{review.get('summary', 'No summary available.')}"
        )

        # --------------------------------------------------------
        # ISSUES
        # --------------------------------------------------------

        issues = review.get("issues", [])

        if issues:

            print("\nIssues:")

            for issue in issues:

                print(
                    f"  - [{issue.get('severity', 'UNKNOWN')}] "
                    f"{issue.get('section', 'UNKNOWN')}: "
                    f"{issue.get('problem', '')}"
                )

        else:

            print("\nIssues:")
            print("  - None")

        # --------------------------------------------------------
        # MISSING INFORMATION
        # --------------------------------------------------------

        missing = review.get("missing_information", [])

        if missing:

            print("\nMissing Information:")

            for item in missing:

                print(
                    f"  - {item.get('section', 'UNKNOWN')}: "
                    f"{item.get('missing', '')}"
                )

        else:

            print("\nMissing Information:")
            print("  - None")

        # --------------------------------------------------------
        # DUPLICATES
        # --------------------------------------------------------

        duplicates = review.get("duplicate_records", [])

        if duplicates:

            print("\nDuplicate Records:")

            for item in duplicates:

                print(
                    f"  - {item.get('record', 'UNKNOWN')}: "
                    f"{item.get('reason', '')}"
                )

        else:

            print("\nDuplicate Records:")
            print("  - None")

        # --------------------------------------------------------
        # UNSUPPORTED CLAIMS
        # --------------------------------------------------------

        unsupported = review.get("unsupported_claims", [])

        if unsupported:

            print("\nUnsupported Claims:")

            for item in unsupported:

                print(
                    f"  - {item.get('claim', '')}: "
                    f"{item.get('reason', '')}"
                )

        else:

            print("\nUnsupported Claims:")
            print("  - None")

        # --------------------------------------------------------
        # RECOMMENDATIONS
        # --------------------------------------------------------

        recommendations = review.get("recommendations", [])

        if recommendations:

            print("\nRecommendations:")

            for recommendation in recommendations:

                print(f"  - {recommendation}")

        else:

            print("\nRecommendations:")
            print("  - None")

        print("\n" + "=" * 70)