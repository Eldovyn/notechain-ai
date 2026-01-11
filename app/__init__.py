from flask import Flask, render_template


def create_app(test_config=None):
    import os
    from .config import Config

    global BASE_DIR
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))

    global app
    app = Flask(__name__, instance_relative_config=True)

    if test_config is None:
        app.config.from_object(Config)
    else:
        app.config.from_object(test_config)

    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    from .error_handlers import register_error_handlers
    from .middlewares import register_middlewares
    from .routers import register_blueprints

    register_blueprints(app)
    register_error_handlers(app)
    register_middlewares(app)

    @app.route("/")
    def index():
        return render_template("index.html")

    return app
