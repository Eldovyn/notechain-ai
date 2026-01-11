from flask import Blueprint, request
from ..controllers import NoteController

note_router = Blueprint("note_router", __name__)
note_controller = NoteController()


@note_router.post("/")
async def get_summary():
    json_data = request.json
    content = json_data.get("content", "")
    return await note_controller.get_summary(content)
