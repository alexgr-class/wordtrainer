from datetime import date
import sqlite3
from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

decks_bp = Blueprint("decks", __name__, url_prefix="/decks")


@decks_bp.route("/")
def list_decks():
    db = current_app.config["DB"]
    languages = db.query("SELECT id, name FROM languages ORDER BY name ASC")
    lang_filter = request.args.get("language_id", "").strip()
    today_str = date.today().isoformat()

    params = [today_str]
    where_clause = ""
    selected_lang_id = None
    if lang_filter.isdigit():
        selected_lang_id = int(lang_filter)
        where_clause = "WHERE d.language_id = ?"
        params.append(selected_lang_id)

    decks = db.query(
        f"""
        SELECT d.id, d.name, d.description, d.language_id, l.name AS language_name,
               COUNT(w.id) AS words_count,
               SUM(CASE WHEN p.due_date IS NOT NULL AND p.due_date <= ? THEN 1 ELSE 0 END) AS due_count
        FROM decks d
        JOIN languages l ON l.id = d.language_id
        LEFT JOIN words w ON w.deck_id = d.id
        LEFT JOIN progress p ON p.word_id = w.id
        {where_clause}
        GROUP BY d.id
        ORDER BY l.name ASC, d.name ASC
        """,
        tuple(params),
    )

    current_lang_id = int(db.get_setting("current_language_id", "1"))
    return render_template(
        "decks.html",
        decks=decks,
        languages=languages,
        selected_lang_id=selected_lang_id,
        current_lang_id=current_lang_id,
    )


@decks_bp.route("/create", methods=["POST"])
def create_deck():
    db = current_app.config["DB"]
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    language_id = request.form.get("language_id", "").strip()
    new_language = request.form.get("new_language", "").strip()

    if not name:
        flash("Название колоды не может быть пустым.", "danger")
        return redirect(url_for("decks.list_decks"))

    try:
        with db.transaction():
            if new_language:
                if len(new_language) > 50:
                    raise ValueError("Название языка не должно превышать 50 символов.")
                existing = db.query_one(
                    "SELECT id FROM languages WHERE lower(name) = lower(?)", (new_language,)
                )
                if existing:
                    lang_id = existing["id"]
                else:
                    lang_id = db.execute(
                        "INSERT INTO languages (name) VALUES (?)", (new_language,)
                    )
            else:
                if not language_id.isdigit():
                    raise ValueError("Необходимо выбрать язык.")
                lang_id = int(language_id)

            db.execute(
                "INSERT INTO decks (name, description, language_id) VALUES (?, ?, ?)",
                (name, description, lang_id),
            )
        flash(f"Колода «{name}» успешно создана.", "success")
    except sqlite3.IntegrityError:
        flash("Колода с таким названием уже существует для выбранного языка.", "danger")
    except ValueError as exc:
        flash(str(exc), "danger")

    return redirect(url_for("decks.list_decks"))


@decks_bp.route("/<int:deck_id>/edit", methods=["POST"])
def edit_deck(deck_id: int):
    db = current_app.config["DB"]
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    language_id = request.form.get("language_id", "").strip()

    if not name or not language_id.isdigit():
        flash("Укажите корректное название колоды и язык.", "danger")
        return redirect(url_for("decks.list_decks"))

    try:
        db.execute(
            "UPDATE decks SET name = ?, description = ?, language_id = ? WHERE id = ?",
            (name, description, int(language_id), deck_id),
        )
        flash(f"Колода «{name}» обновлена.", "success")
    except sqlite3.IntegrityError:
        flash("Колода с таким названием уже существует для выбранного языка.", "danger")

    return redirect(url_for("decks.list_decks"))


@decks_bp.route("/<int:deck_id>/delete", methods=["POST"])
def delete_deck(deck_id: int):
    db = current_app.config["DB"]
    deck = db.query_one("SELECT name FROM decks WHERE id = ?", (deck_id,))
    if deck:
        db.execute("DELETE FROM decks WHERE id = ?", (deck_id,))
        flash(f"Колода «{deck['name']}» и все её слова удалены.", "info")
    return redirect(url_for("decks.list_decks"))
