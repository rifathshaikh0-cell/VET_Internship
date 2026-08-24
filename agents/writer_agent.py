import os
import requests
import json


class WriterAgent:

    def __init__(self, api_key):

        self.api_key = api_key

        self.api_url = (
            "https://generativelanguage.googleapis.com/"
            "v1beta/models/gemini-3.6-flash:generateContent"
        )

    def generate(self, prompt):

        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing from .env"
            )

        headers = {
            "Content-Type": "application/json"
        }

        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": prompt
                        }
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 0.6,
                "maxOutputTokens": 1500
            }
        }

        try:

            response = requests.post(
                self.api_url,
                headers=headers,
                params={
                    "key": self.api_key
                },
                json=payload,
                timeout=120
            )

            if response.status_code != 200:

                print(
                    "Gemini error:",
                    response.status_code
                )

                print(
                    response.text
                )

                return ""

            result = response.json()

            candidates = result.get(
                "candidates",
                []
            )

            if not candidates:
                return ""

            text = (
                candidates[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text", "")
            )

            return text.strip()

        except requests.exceptions.RequestException as error:

            print(
                "Gemini request failed:",
                error
            )

            return ""

    def write_section(
        self,
        heading,
        records
    ):

        source_data = json.dumps(
            records,
            indent=2,
            ensure_ascii=False,
            default=str
        )

        prompt = f"""
You are a professional travel blog writer.

Write the "{heading}" section of a
natural and engaging Goa travel blog.

IMPORTANT RULES:

1. The supplied data is the ONLY source of truth.

2. Use ONLY facts present in the supplied data.

3. Do NOT invent information.

4. Do NOT add outside knowledge.

5. Do NOT guess missing information.

6. Do NOT create prices, ratings, timings,
   locations, attractions, distances,
   historical facts or recommendations
   that are not present in the data.

7. Do NOT copy CSV rows directly.

8. Do NOT write database-style output.

9. Do NOT write:

Name:
Category:
Location:
Rating:

10. Instead, transform the information
into natural paragraphs.

11. Combine related information when
appropriate.

12. Avoid repeating the same fact.

13. Use simple, professional travel-writing
language.

14. Use paragraphs rather than long lists.

15. If a field is missing or empty,
simply do not mention it.

16. Do not mention "CSV", "database",
"source data", or "dataset" in the article.

17. Do not claim that something is
"the best", "famous", "popular", etc.
unless the supplied data supports it.

SOURCE DATA:

{source_data}

Write ONLY the travel article section.
"""

        return self.generate(prompt)