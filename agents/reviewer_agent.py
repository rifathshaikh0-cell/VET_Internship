class ReviewerAgent:

    def __init__(self, groq_api_key):
        self.groq_api_key = groq_api_key
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.model = "openai/gpt-oss-120b"

    def review(self, blog, source_data):

        prompt = f"""
You are a strict factual reviewer for a travel blog.

IMPORTANT:
The SOURCE DATA below is the ONLY source of truth.

Your job is NOT to add information.

Your job is ONLY to:

1. Correct grammar.
2. Improve readability.
3. Remove repetition.
4. Improve paragraph flow.
5. Remove unsupported claims.
6. Remove information that cannot be supported by SOURCE DATA.
7. Keep the article natural and readable.
8. Keep appropriate headings.

STRICT RULES:

- Do NOT add new facts.
- Do NOT use your own knowledge.
- Do NOT search the internet.
- Do NOT infer missing information.
- Do NOT add prices unless they appear in SOURCE DATA.
- Do NOT add ratings unless they appear in SOURCE DATA.
- Do NOT add timings unless they appear in SOURCE DATA.
- Do NOT add distances unless they appear in SOURCE DATA.
- Do NOT add historical facts unless they appear in SOURCE DATA.
- Do NOT add attractions unless they appear in SOURCE DATA.
- Do NOT add wildlife/species unless they appear in SOURCE DATA.
- Do NOT add safety advice unless it appears in SOURCE DATA.
- Do NOT add recommendations unless they appear in SOURCE DATA.

If a sentence in the BLOG cannot be supported by SOURCE DATA,
remove that sentence.

SOURCE DATA:
{source_data}

BLOG TO REVIEW:
{blog}

Return ONLY the corrected blog.
"""

        headers = {
            "Authorization": f"Bearer {self.groq_api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.2,
            "max_tokens": 2000
        }

        try:

            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=120
            )

            print("Groq status:", response.status_code)

            response.raise_for_status()

            result = response.json()

            return result["choices"][0]["message"]["content"]

        except Exception as e:

            print("Reviewer error:", e)

            # If reviewer fails, return original draft
            return blog