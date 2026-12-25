from flask import Blueprint, current_app, jsonify, render_template, request

from services import TrainingService

training_bp = Blueprint("training", __name__)


def _parse_deck_id():
    raw = request.args.get("deck_id", "").strip()
    return int(raw) if raw.isdigit() else None


@training_bp.route("/train")
def train_page():
    db = current_app.config["DB"]
    lang_id = int(db.get_setting("current_language_id", "1"))
    daily_limit = int(db.get_setting("daily_new_limit", "10"))
    deck_id = _parse_deck_id()

    service = TrainingService(db)
    session_data = service.build_train_session(
        language_id=lang_id,
        deck_id=deck_id,
        new_limit=daily_limit,
    )

    return render_template(
        "train.html",
        cards=session_data["cards"],
        insufficient_warning=session_data["insufficient_warning"],
    )


@training_bp.route("/quick-review")
def quick_review_page():
    db = current_app.config["DB"]
    lang_id = int(db.get_setting("current_language_id", "1"))
    deck_id = _parse_deck_id()

    service = TrainingService(db)
    cards = service.build_quick_review_session(
        language_id=lang_id,
        deck_id=deck_id,
    )

    return render_template("quick_review.html", cards=cards)


@training_bp.route("/api/train/answer", methods=["POST"])
def api_train_answer():
    db = current_app.config["DB"]
    payload = request.get_json(silent=True) or {}
    word_id = payload.get("word_id")
    quality = payload.get("quality")

    if not isinstance(word_id, int) or not isinstance(quality, int):
        return jsonify({"error": "Некорректные параметры запроса"}), 400

    service = TrainingService(db)
    try:
        res = service.record_review(word_id=word_id, mode="train", quality=quality)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 404

    return jsonify(
        {
            "ok": True,
            "ease_factor": res.ease_factor,
            "interval_days": res.interval_days,
            "repetitions": res.repetitions,
            "due_date": res.due_date.isoformat(),
        }
    )


@training_bp.route("/api/quick-review/answer", methods=["POST"])
def api_quick_review_answer():
    db = current_app.config["DB"]
    payload = request.get_json(silent=True) or {}
    word_id = payload.get("word_id")
    quality = payload.get("quality")

    if not isinstance(word_id, int) or not isinstance(quality, int):
        return jsonify({"error": "Некорректные параметры запроса"}), 400

    service = TrainingService(db)
    try:
        res = service.record_review(word_id=word_id, mode="quick", quality=quality)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 404

    return jsonify(
        {
            "ok": True,
            "ease_factor": res.ease_factor,
            "interval_days": res.interval_days,
            "repetitions": res.repetitions,
            "due_date": res.due_date.isoformat(),
        }
    )
