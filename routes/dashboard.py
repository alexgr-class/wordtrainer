from flask import Blueprint, current_app, flash, redirect, render_template, url_for

from services import DemoLoader, StatsService

dashboard_bp = Blueprint("dashboard", __name__)


def _get_current_language_id(db) -> int:
    val = db.get_setting("current_language_id")
    if val:
        row = db.query_one("SELECT id FROM languages WHERE id = ?", (int(val),))
        if row:
            return row["id"]
    first = db.query_one("SELECT id FROM languages ORDER BY id LIMIT 1")
    if first:
        db.set_setting("current_language_id", str(first["id"]))
        return first["id"]
    return 1


@dashboard_bp.route("/")
def index():
    db = current_app.config["DB"]
    lang_id = _get_current_language_id(db)
    daily_limit = int(db.get_setting("daily_new_limit", "10"))

    stats_service = StatsService(db)
    summary = stats_service.get_summary(lang_id, daily_new_limit=daily_limit)

    decks = db.query(
        """
        SELECT d.id, d.name,
               COUNT(w.id) AS total_words
        FROM decks d
        LEFT JOIN words w ON w.deck_id = d.id
        WHERE d.language_id = ?
        GROUP BY d.id
        ORDER BY d.name ASC
        """,
        (lang_id,),
    )

    total_words_all = db.query_one("SELECT COUNT(*) AS cnt FROM words")["cnt"]
    dismissed = db.get_setting("demo_prompt_dismissed", "0") == "1"
    show_demo_banner = (total_words_all == 0) and (not dismissed)

    return render_template(
        "dashboard.html",
        summary=summary,
        decks=decks,
        show_demo_banner=show_demo_banner,
    )


@dashboard_bp.route("/demo/load", methods=["POST"])
def load_demo():
    db = current_app.config["DB"]
    loader = DemoLoader(db, current_app.config["DEMO_DATA_PATH"])
    try:
        result = loader.load(reset=False)
        flash(
            f"Демонстрационные данные загружены: {result['decks']} колод, {result['words']} слов.",
            "success",
        )
    except Exception as exc:
        flash(f"Ошибка загрузки демонстрационных данных: {exc}", "danger")
    return redirect(url_for("dashboard.index"))


@dashboard_bp.route("/demo/dismiss", methods=["POST"])
def dismiss_demo():
    db = current_app.config["DB"]
    db.set_setting("demo_prompt_dismissed", "1")
    return redirect(url_for("dashboard.index"))
