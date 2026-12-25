from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for

from config import CATEGORIES

words_bp = Blueprint("words", __name__)


@words_bp.route("/decks/<int:deck_id>/words")
def list_words(deck_id: int):
    db = current_app.config["DB"]
    deck = db.query_one(
        """
        SELECT d.id, d.name, d.description, d.language_id, l.name AS language_name
        FROM decks d
        JOIN languages l ON l.id = d.language_id
        WHERE d.id = ?
        """,
        (deck_id,),
    )
    if deck is None:
        abort(404)

    words = db.query(
        """
        SELECT w.id, w.word, w.translation, w.example, w.category,
               p.repetitions, p.interval_days, p.due_date, p.ease_factor
        FROM words w
        JOIN progress p ON p.word_id = w.id
        WHERE w.deck_id = ?
        ORDER BY w.id DESC
        """,
        (deck_id,),
    )

    return render_template(
        "words.html",
        deck=deck,
        words=words,
        categories=CATEGORIES,
    )


@words_bp.route("/decks/<int:deck_id>/words/create", methods=["POST"])
def create_word(deck_id: int):
    db = current_app.config["DB"]
    word = request.form.get("word", "").strip()
    translation = request.form.get("translation", "").strip()
    example = request.form.get("example", "").strip()
    category = request.form.get("category", "другое").strip()

    if not word or not translation:
        flash("Поля «Слово» и «Перевод» обязательны для заполнения.", "danger")
        return redirect(url_for("words.list_words", deck_id=deck_id))

    if category not in CATEGORIES:
        category = "Другое"

    with db.transaction():
        word_id = db.execute(
            """
            INSERT INTO words (deck_id, word, translation, example, category)
            VALUES (?, ?, ?, ?, ?)
            """,
            (deck_id, word, translation, example, category),
        )
        db.execute("INSERT INTO progress (word_id) VALUES (?)", (word_id,))

    flash(f"Слово «{word}» добавлено в колоду.", "success")
    return redirect(url_for("words.list_words", deck_id=deck_id))


@words_bp.route("/words/<int:word_id>/edit", methods=["POST"])
def edit_word(word_id: int):
    db = current_app.config["DB"]
    row = db.query_one("SELECT deck_id FROM words WHERE id = ?", (word_id,))
    if row is None:
        abort(404)
    deck_id = row["deck_id"]

    word = request.form.get("word", "").strip()
    translation = request.form.get("translation", "").strip()
    example = request.form.get("example", "").strip()
    category = request.form.get("category", "Другое").strip()

    if not word or not translation:
        flash("Поля «Слово» и «Перевод» обязательны для заполнения.", "danger")
        return redirect(url_for("words.list_words", deck_id=deck_id))

    if category not in CATEGORIES:
        category = "Другое"

    db.execute(
        """
        UPDATE words
        SET word = ?, translation = ?, example = ?, category = ?
        WHERE id = ?
        """,
        (word, translation, example, category, word_id),
    )
    flash(f"Слово «{word}» обновлено.", "success")
    return redirect(url_for("words.list_words", deck_id=deck_id))


@words_bp.route("/words/<int:word_id>/delete", methods=["POST"])
def delete_word(word_id: int):
    db = current_app.config["DB"]
    row = db.query_one("SELECT deck_id, word FROM words WHERE id = ?", (word_id,))
    if row is None:
        abort(404)
    db.execute("DELETE FROM words WHERE id = ?", (word_id,))
    flash(f"Слово «{row['word']}» удалено.", "info")
    return redirect(url_for("words.list_words", deck_id=row["deck_id"]))
