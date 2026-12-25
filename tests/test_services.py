from datetime import date
import json
import pytest

from config import DEMO_DATA_PATH
from db import Database
from services import DemoLoader, DistractorService, QueueService, StatsService, TrainingService


def test_demo_loader_and_validation(tmp_path):
    db = Database(tmp_path / "test.db")
    db.init_db()

    loader = DemoLoader(db, DEMO_DATA_PATH)
    res = loader.load(reset=False)
    assert res["decks"] == 5
    assert res["words"] == 100

    # Некорректный JSON должен отклоняться без изменения базы данных
    bad_file = tmp_path / "bad.json"
    bad_file.write_text(json.dumps({"language": "английский", "decks": []}), encoding="utf-8")
    bad_loader = DemoLoader(db, bad_file)
    with pytest.raises(ValueError):
        bad_loader.load(reset=True)
    assert db.query_one("SELECT COUNT(*) AS cnt FROM words")["cnt"] == 100


def test_daily_queue_limit_and_quick_review(tmp_path):
    db = Database(tmp_path / "test.db")
    db.init_db()
    DemoLoader(db, DEMO_DATA_PATH).load(reset=False)

    lang_id = int(db.get_setting("current_language_id"))
    today = date(2026, 12, 23)
    queue_svc = QueueService(db)
    train_svc = TrainingService(db)

    # Изначально в быстром повторении 0 слов к повторению
    assert len(queue_svc.get_quick_review_queue(lang_id, today=today)) == 0

    # Дневная очередь соблюдает лимит новых слов (new_limit = 5)
    q1 = queue_svc.get_daily_queue(lang_id, new_limit=5, today=today)
    assert len(q1) == 5

    # Проходим 3 новых слова сегодня
    for w in q1[:3]:
        train_svc.record_review(w["id"], mode="train", quality=5, today=today)

    # Остаток новых слов на сегодня должен быть равен 2
    q2 = queue_svc.get_daily_queue(lang_id, new_limit=5, today=today)
    assert len(q2) == 2

    # На следующий день эти 3 слова попадают в быстрое повторение
    tomorrow = date(2026, 12, 24)
    qr = queue_svc.get_quick_review_queue(lang_id, today=tomorrow)
    assert len(qr) == 3


def test_distractors_same_category_priority(tmp_path):
    db = Database(tmp_path / "test.db")
    db.init_db()
    DemoLoader(db, DEMO_DATA_PATH).load(reset=False)

    lang_id = int(db.get_setting("current_language_id"))
    word = db.query_one(
        "SELECT id, deck_id, word, translation, category FROM words WHERE category = 'существительное' LIMIT 1"
    )
    ds = DistractorService(db)
    opts = ds.get_options(word, language_id=lang_id)
    assert opts["insufficient"] is False
    assert len(opts["options"]) == 4
    assert sum(1 for o in opts["options"] if o["is_correct"]) == 1


def test_stats_summary_and_flask_routes(tmp_path):
    from app import create_app

    app = create_app(db_path=tmp_path / "web.db", demo_data_path=DEMO_DATA_PATH)
    app.config["TESTING"] = True
    client = app.test_client()

    # Дашборд открывается успешно
    assert client.get("/").status_code == 200
    # Загрузка демонстрационных данных через POST
    resp = client.post("/demo/load", follow_redirects=True)
    assert resp.status_code == 200
    assert client.get("/decks/").status_code == 200
    assert client.get("/train").status_code == 200
    assert client.get("/quick-review").status_code == 200
    assert client.get("/stats").status_code == 200
    assert client.get("/settings/").status_code == 200
