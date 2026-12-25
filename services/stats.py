from flask import Blueprint, current_app, jsonify, render_template

from services import StatsService

stats_bp = Blueprint("stats", __name__)


@stats_bp.route("/stats")
def stats_page():
    db = current_app.config["DB"]
    lang_id = int(db.get_setting("current_language_id", "1"))
    daily_limit = int(db.get_setting("daily_new_limit", "10"))

    service = StatsService(db)
    summary = service.get_summary(lang_id, daily_new_limit=daily_limit)
    daily_activity = service.get_daily_activity(lang_id)

    return render_template(
        "stats.html",
        summary=summary,
        daily_activity=daily_activity,
    )


@stats_bp.route("/api/stats/daily")
def api_daily_stats():
    db = current_app.config["DB"]
    lang_id = int(db.get_setting("current_language_id", "1"))
    service = StatsService(db)
    return jsonify(service.get_daily_activity(lang_id))
