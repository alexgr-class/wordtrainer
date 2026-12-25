import sqlite3
import pytest
from db import Database


def test_foreign_keys_and_cascade(tmp_path):
    db = Database(tmp_path / "test.db")
    db.init_db()

    en = db.query_one("SELECT id FROM languages WHERE name = 'английский'")
    deck_id = db.execute(
        "INSERT INTO decks (name, description, language_id) VALUES (?, ?, ?)",
        ("Тестовая", "", en["id"]),
    )
    word_id = db.execute(
        "INSERT INTO words (deck_id, word, translation, category) VALUES (?, ?, ?, ?)",
        (deck_id, "cat", "кошка", "существительное"),
    )
    db.execute("INSERT INTO progress (word_id) VALUES (?)", (word_id,))
    db.execute(
        "INSERT INTO reviews (word_id, mode, quality) VALUES (?, 'train', 5)",
        (word_id,),
    )

    # Удаление языка с привязанными колодами должно вызывать ошибку
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("DELETE FROM languages WHERE id = ?", (en["id"],))

    # Удаление колоды должно каскадно удалять слова, прогресс и историю ответов
    db.execute("DELETE FROM decks WHERE id = ?", (deck_id,))
    assert db.query_one("SELECT COUNT(*) AS cnt FROM words")["cnt"] == 0
    assert db.query_one("SELECT COUNT(*) AS cnt FROM progress")["cnt"] == 0
    assert db.query_one("SELECT COUNT(*) AS cnt FROM reviews")["cnt"] == 0
