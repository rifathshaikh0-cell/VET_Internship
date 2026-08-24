import json


class PromptBuilderAgent:

    def __init__(self):
        pass

    # ============================================================
    # BUILD FINAL PROMPT
    # ============================================================

    def build_prompt(
        self,
        planner_output,
        selected_data,
        review_result
    ):

        # ------------------------------------------------------------
        # Convert any pandas DataFrames in selected_data into plain
        # JSON-serializable lists of dicts before building the prompt.
        # ------------------------------------------------------------

        serializable_data = {}

        for dataset_name, records in selected_data.items():

            if hasattr(records, "to_dict"):

                serializable_data[dataset_name] = records.to_dict(
                    orient="records"
                )

            else:

                serializable_data[dataset_name] = records

        final_prompt = f"""
You are a professional travel blog writer.

Your task is to write a complete travel blog using ONLY the
information provided below.

============================================================
PLANNER OUTPUT
============================================================

{json.dumps(
    planner_output,
    indent=2,
    ensure_ascii=False
)}

============================================================
REVIEW RESULT
============================================================

{json.dumps(
    review_result,
    indent=2,
    ensure_ascii=False
)}

============================================================
SELECTED DATA
============================================================

{json.dumps(
    serializable_data,
    indent=2,
    ensure_ascii=False,
    default=str
)}

============================================================
STRICT CONTENT RULES
============================================================

1. Use ONLY the information present in the selected data.

2. Do NOT invent facts.

3. Do NOT guess missing information.

4. Do NOT create:
   - prices
   - timings
   - distances
   - ratings
   - historical facts
   - transportation information
   - accommodation information
   - activities
   - events
   - recommendations

   unless that information exists in the provided data.

5. Follow the structure provided by the Planner.

6. Follow the Review Agent's recommendations.

7. Do not use information identified by the Review Agent as
   unsupported.

8. Avoid unnecessary repetition.

9. If information is missing, simply do not include it.

10. Keep the writing natural, useful and readable.

11. Do not mention:
    - CSV
    - datasets
    - agents
    - AI
    - prompts
    - internal processing

12. Do not add information from your own knowledge.

13. Be COMPREHENSIVE, not selective. For every category or
    subheading you create (e.g. beaches, forts, museums,
    restaurants, stays, activities, events), include EVERY
    distinct record from the supplied data that belongs to
    that category — not just a few representative examples.

14. Do not omit a record for the sake of brevity or to keep
    the article shorter. The only valid reasons to leave a
    record out are: it was flagged as a duplicate or
    unsupported by the Review Agent, or it is a dummy/
    placeholder/empty row.

15. If a section's supplied data contains many records
    (e.g. 40-80 places), organize them under clear
    subheadings so the section stays readable, but still
    include all of them rather than trimming the list down.

============================================================
BLOG STRUCTURE
============================================================

Create:

- A suitable title
- Introduction
- Planner-defined sections
- Relevant travel information
- Conclusion

The blog must be based strictly on the supplied data.

Return ONLY the blog content.
"""

        return final_prompt