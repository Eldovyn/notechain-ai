from flask import jsonify
from ..utils import GeminiSummaryTagger, Validation


class NoteController:
    def __init__(self):
        self.summary_tagger = GeminiSummaryTagger()

    async def get_summary(self, content):
        errors = {}
        await Validation.validate_required_text_async(errors, "content", content)
        if errors:
            return jsonify({"errors": errors, "message": "validation error"}), 400
        data = await self.summary_tagger.summarize_and_tag(content)
        summary = data.summary
        tags = data.tags
        return jsonify({"data": {"summary": summary, "tags": tags}}), 200
