# WordTrainer

Локальное кроссплатформенное веб-приложение для изучения иностранных слов с применением метода интервального повторения и адаптацией расписания занятий под индивидуальный прогресс пользователя.

## Установка и запуск

1. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
2. Один раз скачайте локальные файлы Bootstrap 5 и Chart.js в папку `static/` (после этого приложение полностью автономно и работает без интернета):
   ```bash
   python download_assets.py
   ```
3. Запустите приложение:
   ```bash
   python app.py
   ```
4. Откройте в браузере: `http://127.0.0.1:5000`

## Запуск тестов

```bash
pytest
```

```mermaid
flowchart TB
    subgraph Client ["Клиент (браузер)"]
        UI["HTML / Bootstrap 5 / Chart.js"]
    end

    subgraph Server ["Веб-приложение (Python 3 + Flask)"]
        subgraph Presentation ["Слой представления"]
            TPL["Шаблоны Jinja2"]
        end

        subgraph Routing ["Слой маршрутизации"]
            BP["Flask Blueprints<br/>(dashboard, decks, words, training, stats, settings)"]
        end

        subgraph Logic ["Слой бизнес-логики"]
            SM2["SM2Calculator"]
            Queue["QueueService"]
            Dist["DistractorService"]
            Training["TrainingService"]
            Stats["StatsService"]
            Demo["DemoLoader"]
        end

        subgraph DataLayer ["Слой доступа к данным (DAL)"]
            DAL["Database"]
        end
    end

    subgraph Storage ["Слой хранения данных"]
        DB[("SQLite<br/>wordtrainer.db")]
        JSON[("data/demodata.json")]
    end

    UI <-->|HTTP / HTML / JSON| BP
    BP --> TPL
    BP --> Logic
    Logic --> DAL
    Demo --> JSON
    DAL <-->|SQL| DB
```
