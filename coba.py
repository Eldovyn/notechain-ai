import os
from typing import List, Optional

from pydantic import BaseModel, Field
from google import genai
from google.genai import types


class SummaryAndTags(BaseModel):
    summary: str = Field(description="Ringkasan 2-4 kalimat dalam bahasa Indonesia.")
    tags: List[str] = Field(description="3-8 tag relevan, huruf kecil, tanpa #.")


class GeminiSummaryTagger:
    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-2.5-flash"):
        self.client = genai.Client(api_key=api_key) if api_key else genai.Client()
        self.model = model

    def summarize_and_tag(self, content: str) -> SummaryAndTags:
        prompt = f"""
Berdasarkan konten berikut, buat JSON dengan field:
- summary (2-4 kalimat, bahasa Indonesia)
- tags (3-8 item, huruf kecil, tanpa #, spesifik)

Konten:
{content}
""".strip()

        resp = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=SummaryAndTags,
            ),
        )
        return SummaryAndTags.model_validate_json(resp.text)


if __name__ == "__main__":
    tagger = GeminiSummaryTagger(api_key="AIzaSyBWRdPGXdJttgw3bc6c8Hx5Vh8SQvwo2kw")
    result = tagger.summarize_and_tag("Tulis konten kamu di sini...")

    summary = result.summary
    tags = result.tags

    print("SUMMARY:", summary)
    print("TAGS:", tags)
