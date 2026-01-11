from typing import List, Optional
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from ..config import gemini_api_key


class SummaryAndTags(BaseModel):
    summary: str = Field(description="Ringkasan 2-4 kalimat dalam bahasa Indonesia.")
    tags: List[str] = Field(description="3-8 tag relevan, huruf kecil, tanpa #.")


class GeminiSummaryTagger:
    def __init__(self, model: str = "gemini-2.5-flash"):
        self.client = genai.Client(api_key=gemini_api_key)
        self.model = model

    async def summarize_and_tag(self, content: str) -> SummaryAndTags:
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
