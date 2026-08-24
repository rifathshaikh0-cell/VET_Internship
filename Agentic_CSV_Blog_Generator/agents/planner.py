import json
from google import genai


class PlannerAgent:

    def __init__(self, api_key):

        self.client = genai.Client(
            api_key=api_key
        )

        self.model = "gemini-3.6-flash"

    # ============================================================
    # CREATE DATASET SUMMARY
    # ============================================================

    def create_dataset_summary(self, datasets):

        summary = []

        print("Creating dataset summary...")

        for name, df in datasets.items():

            columns = [
                str(column)
                for column in df.columns
            ]

            summary.append({
                "dataset": name,
                "rows": len(df),
                "columns": columns
            })

        print(
            f"✓ Found {len(summary)} datasets."
        )

        return summary

    # ============================================================
    # BUILD PLANNER PROMPT
    # ============================================================

    def build_prompt(self, user_request, datasets):

        summary = self.create_dataset_summary(
            datasets
        )

        prompt = f"""
You are a travel content planning agent.

The user wants a travel blog based on this request:

USER REQUEST:
{user_request}

The available datasets are:

{json.dumps(summary, indent=2)}

Your task is to create a blog plan specifically for the user's request.

IMPORTANT RULES:

1. The user's request is the PRIMARY instruction.
2. Do NOT create a generic Goa travel guide unless the user explicitly asks for one.
3. Identify exactly what the user is asking for.
4. Select only the datasets that are relevant to that request.
5. Use only dataset names that actually exist in the provided dataset list.
6. Do NOT invent dataset names.
7. Do NOT put every dataset into every section.
8. Each section must specify the datasets required for that section.
9. The number of items requested by the user must be respected.
10. If the user asks for "Top 10", the final blog must contain exactly 10 items.
11. If the user asks for waterfalls, focus on waterfalls.
12. If the user asks for beaches, focus on beaches.
13. If the user asks for restaurants, focus on restaurants.
14. Do not add unrelated travel sections such as hotels, transport, events or food unless they are relevant to the user's request.
15. The plan should contain enough structure for another agent to retrieve the correct data and generate the blog.

For example, if the user asks:

"List top 10 waterfalls of Goa"

the plan should focus on:

- identifying waterfall-related records
- selecting the top 10 waterfalls
- providing useful information about each waterfall
- optionally including reviews if available and relevant

It should NOT create sections about hotels, restaurants, festivals or general transportation.

Return ONLY valid JSON.

Required JSON format:

{{
    "title": "Blog title based on the user request",
    "user_request": "{user_request}",
    "sections": [
        {{
            "section_number": 1,
            "title": "Section title",
            "purpose": "Explain what this section should contain.",
            "data_sources": ["actual_dataset_name"]
        }}
    ]
}}
"""

        return prompt

    # ============================================================
    # PLAN
    # ============================================================

    def create_plan(self, user_request, datasets):

        print(
            "\nStarting Planner Agent..."
        )

        prompt = self.build_prompt(
            user_request,
            datasets
        )

        try:

            response = (
                self.client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )
            )

            text = response.text.strip()

            # ----------------------------------------------------
            # Remove markdown JSON fences
            # ----------------------------------------------------

            if text.startswith("```"):

                text = text.replace(
                    "```json",
                    ""
                )

                text = text.replace(
                    "```",
                    ""
                )

                text = text.strip()

            # ----------------------------------------------------
            # Convert response to JSON
            # ----------------------------------------------------

            plan = json.loads(
                text
            )

            # ----------------------------------------------------
            # Validate plan
            # ----------------------------------------------------

            if "title" not in plan:

                raise ValueError(
                    "Planner response missing title."
                )

            if "sections" not in plan:

                raise ValueError(
                    "Planner response missing sections."
                )

            if not isinstance(
                plan["sections"],
                list
            ):

                raise ValueError(
                    "Planner sections must be a list."
                )

            print(
                "✓ Planner Agent completed successfully."
            )

            return plan

        except Exception as e:

            error_text = str(e)

            is_network_error = (
                "getaddrinfo failed" in error_text
                or "Name or service not known" in error_text
                or "Temporary failure in name resolution" in error_text
                or "Failed to establish a new connection" in error_text
            )

            if is_network_error:

                print(
                    "✗ Planner Agent failed: could not reach "
                    "Google's Gemini API (DNS/network error)."
                )

                print(
                    "  This is NOT a bug in this script — your "
                    "machine could not resolve/connect to "
                    "generativelanguage.googleapis.com."
                )

                print(
                    "  Things to check:\n"
                    "    1. Confirm you have working internet right now.\n"
                    "    2. If you're on a VPN or a school/office/corporate "
                    "network, try disabling it or switching networks "
                    "(e.g. a mobile hotspot).\n"
                    "    3. Check firewall/antivirus isn't blocking Python's "
                    "outbound connections.\n"
                    "    4. Try flushing DNS (Windows: ipconfig /flushdns).\n"
                    "    5. Test directly: ping generativelanguage.googleapis.com"
                )

            else:

                print(
                    f"✗ Planner Agent failed: {e}"
                )

            return None