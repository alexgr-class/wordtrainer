"""Одноразовый скрипт для локальной загрузки Bootstrap 5 и Chart.js в папку static/."""
from pathlib import Path
import urllib.request

BASE_DIR = Path(__file__).resolve().parent

ASSETS = {
    "static/css/bootstrap.min.css": "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css",
    "static/js/bootstrap.bundle.min.js": "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js",
    "static/js/chart.umd.min.js": "https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js",
}


def main():
    for rel_path, url in ASSETS.items():
        target = BASE_DIR / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        print(f"Скачивание {url} -> {rel_path} ...")
        urllib.request.urlretrieve(url, target)
    print("Готово! Все статические библиотеки сохранены локально.")


if __name__ == "__main__":
    main()

