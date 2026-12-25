from pathlib import Path
from typing import Optional
from flask import Flask

from config import DB_PATH, DEMO_DATA_PATH, SECRET_KEY
from db import Database
from routes import (
    dashboard_bp,
    decks_bp,
    settings_bp,
    stats_bp,
    training_bp,
    words_bp,
)


def create_app(
    db_path: Optional[str | Path] = None,
    demo_data_path: Optional[str | Path] = None,
) -> Flask:
    app = Flask(__name__)
    app.secret_key = SECRET_KEY

    db = Database(db_path or DB_PATH)
    db.init_db()

    app.config["DB"] = db
    app.config["DEMO_DATA_PATH"] = Path(demo_data_path or DEMO_DATA_PATH)

    @app.context_processor
    def inject_current_language():
        lang_id_raw = db.get_setting("current_language_id")
        current_language = None
        if lang_id_raw and lang_id_raw.isdigit():
            current_language = db.query_one(
                "SELECT id, name FROM languages WHERE id = ?",
                (int(lang_id_raw),),
            )
        if current_language is None:
            current_language = db.query_one("SELECT id, name FROM languages ORDER BY id LIMIT 1")
        return {"current_language": current_language}

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(decks_bp)
    app.register_blueprint(words_bp)
    app.register_blueprint(training_bp)
    app.register_blueprint(stats_bp)
    app.register_blueprint(settings_bp)

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(host="127.0.0.1", port=5000, debug=True)

