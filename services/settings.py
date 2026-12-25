import sqlite3
from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from services import DemoLoader

settings_bp = Blueprint("settings", __name__, url_prefix="/settings")


@settings_bp.route("/", methods=["GET", "POST"])
def settings_page():
    db = current_app.config["DB"]

    if request.method == "POST":
        lang_id = request.form.get("current_language_id", "").strip()
        daily_limit = request.form.get("daily_new_limit", "").strip()

        if not lang_id.isdigit() or not db.query_one(
            "SELECT id FROM languages WHERE id = ?", (int(lang_id),)
        ):
            flash("Выбран некорректный язык.", "danger")
            return redirect(url_for("settings.settings_page"))

        if not daily_limit.isdigit() or int(daily_limit) < 1:
            flash("Дневной лимит новых слов должен быть положительным целым числом.", "danger")
            return redirect(url_for("settings.settings_page"))

        db.set_setting("current_language_id", lang_id)
        db.set_setting("daily_new_limit", daily_limit)
        flash("Настройки сохранены.", "success")
        return redirect(url_for("settings.settings_page"))

    languages = db.query(
        """
        SELECT l.id, l.name, COUNT(d.id) AS decks_count
        FROM languages l
        LEFT JOIN decks d ON d.language_id = l.id
        GROUP BY l.id
        ORDER BY l.name ASC
        """
    )
    current_lang_id = int(db.get_setting("current_language_id", "1"))
    daily_limit = int(db.get_setting("daily_new_limit", "10"))

    return render_template(
        "settings.html",
        languages=languages,
        current_lang_id=current_lang_id,
        daily_limit=daily_limit,
    )


@settings_bp.route("/languages/add", methods=["POST"])
def add_language():
    db = current_app.config["DB"]
    name = request.form.get("name", "").strip()

    if not name:
        flash("Введите название языка.", "danger")
        return redirect(url_for("settings.settings_page"))
    if len(name) > 50:
        flash("Название языка не должно превышать 50 символов.", "danger")
        return redirect(url_for("settings.settings_page"))

    try:
        db.execute("INSERT INTO languages (name) VALUES (?)", (name,))
        flash(f"Язык «{name}» добавлен в справочник.", "success")
    except sqlite3.IntegrityError:
        flash("Такой язык уже существует в справочнике.", "warning")

    return redirect(url_for("settings.settings_page"))


@settings_bp.route("/languages/<int:lang_id>/delete", methods=["POST"])
def delete_language(lang_id: int):
    db = current_app.config["DB"]
    row = db.query_one(
        """
        SELECT l.id, l.name, COUNT(d.id) AS decks_count
        FROM languages l
        LEFT JOIN decks d ON d.language_id = l.id
        WHERE l.id = ?
        GROUP BY l.id
        """,
        (lang_id,),
    )
    if row is None:
        flash("Язык не найден.", "warning")
        return redirect(url_for("settings.settings_page"))

    if row["decks_count"] > 0:
        flash(
            f"Невозможно удалить язык «{row['name']}»: к нему привязано колод — {row['decks_count']}.",
            "danger",
        )
        return redirect(url_for("settings.settings_page"))

    total_langs = db.query_one("SELECT COUNT(*) AS cnt FROM languages")["cnt"]
    if total_langs <= 1:
        flash("В справочнике должен оставаться хотя бы один язык.", "warning")
        return redirect(url_for("settings.settings_page"))

    db.execute("DELETE FROM languages WHERE id = ?", (lang_id,))

    current_lang_id = int(db.get_setting("current_language_id", "0"))
    if current_lang_id == lang_id:
        fallback = db.query_one("SELECT id FROM languages ORDER BY id LIMIT 1")
        if fallback:
            db.set_setting("current_language_id", str(fallback["id"]))

    flash(f"Язык «{row['name']}» удалён.", "info")
    return redirect(url_for("settings.settings_page"))


@settings_bp.route("/reset-demo", methods=["POST"])
def reset_demo():
    db = current_app.config["DB"]
    loader = DemoLoader(db, current_app.config["DEMO_DATA_PATH"])
    try:
        result = loader.load(reset=True)
        flash(
            f"Словарь сброшен. Загружены демонстрационные данные: {result['decks']} колод, {result['words']} слов.",
            "success",
        )
    except Exception as exc:
        flash(f"Не удалось загрузить демонстрационные данные: {exc}", "danger")
    return redirect(url_for("settings.settings_page"))
