from .note import note_router


def register_blueprints(app):
    app.register_blueprint(note_router, url_prefix="/note")
