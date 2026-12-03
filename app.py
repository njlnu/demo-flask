import importlib.util
import os
from pathlib import Path
from secrets import token_hex

from flask import Flask, jsonify, render_template, request, session

from loginom import check_user_id

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or token_hex(32)
BASE_DIR = Path(__file__).parent


def load_business_rules():
    spec = importlib.util.spec_from_file_location("business_rules", BASE_DIR / "business-rules.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def render_page(error=None, status=200, **results):
    return render_template("index.html", user_id=session.get("user_id"), error=error, **results), status


@app.get("/")
def index():
    return render_page()


@app.post("/login")
def login():
    session.clear()
    value = request.form.get("user_id", "").strip()
    if not value.isascii() or not value.isdecimal() or len(value) > 19:
        return render_page("user_id должен быть положительным целым числом", 400)

    user_id = int(value)
    if not 0 < user_id <= 2**63 - 1:
        return render_page("user_id вне допустимого диапазона", 400)

    try:
        exists = check_user_id(user_id)
    except Exception:
        app.logger.exception("Не удалось проверить user_id в Loginom")
        return render_page("Не удалось проверить ID клиента в Loginom", 502)

    if not exists:
        return render_page(f"Клиент с user_id {user_id} не найден", 404)

    session["user_id"] = user_id
    return render_page()


@app.post("/logout")
def logout():
    session.clear()
    return render_page()


def get_analysis(user_id):
    rules = load_business_rules()
    products = rules.get_user_history(user_id)
    if not products:
        return {"products": [], "prompt_text": None, "recommendation": None}

    products_text = rules.build_products_text(products)
    prompt_text, recommendation = rules.ask_gigachat(user_id, products_text)
    return {"products": products, "prompt_text": prompt_text, "recommendation": recommendation}


@app.post("/history")
def history():
    user_id = session.get("user_id")
    if user_id is None:
        return render_page("Сначала авторизуйтесь по user_id", 403)

    try:
        results = get_analysis(user_id)
    except Exception:
        app.logger.exception("Не удалось выполнить анализ покупок")
        return render_page("Не удалось получить историю покупок или рекомендацию", 502)

    error = None if results["products"] else "В истории клиента нет покупок"
    return render_page(error, **results)


@app.post("/api/history")
def api_history():
    user_id = session.get("user_id")
    if user_id is None:
        return jsonify(error="Сначала авторизуйтесь"), 403

    try:
        results = get_analysis(user_id)
    except Exception:
        app.logger.exception("Не удалось выполнить анализ покупок")
        return jsonify(error="Не удалось получить историю покупок или рекомендацию"), 502

    return jsonify(user_id=user_id, **results)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port)
