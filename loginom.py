from pathlib import Path
import os

from dotenv import load_dotenv
import requests

load_dotenv(Path(__file__).with_name(".env"))
LOGINOM_URL = os.getenv("LOGINOM_URL", "").strip().rstrip("/")


def get_rows(method: str, user_id: int) -> list[dict]:
    package_url, _, name = LOGINOM_URL.rpartition("/")
    if not package_url or name != "GetUserHistory":
        raise RuntimeError("Укажите URL метода GetUserHistory в LOGINOM_URL.")

    response = requests.post(
        f"{package_url}/{method}",
        json={"Variables": {"user_id": user_id}},
        timeout=30,
    )
    response.raise_for_status()
    rows = response.json()["DataSet"]["Rows"]
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("Loginom вернул некорректный набор строк.")
    return rows


def check_user_id(user_id: int) -> bool:
    rows = get_rows("CheckUserId", user_id)
    if not rows:
        return False
    if rows != [{"user_id": user_id}]:
        raise ValueError("CheckUserId вернул результат для другого пользователя.")
    return True
