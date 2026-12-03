import os

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_gigachat.chat_models import GigaChat

from loginom import get_rows

api_key = os.getenv("GIGA_KEY")
ca_bundle = os.getenv("GIGACHAT_CA_BUNDLE") or None
llm = (
    GigaChat(
        credentials=api_key,
        model="GigaChat-2",
        verify_ssl_certs=True,
        ca_bundle_file=ca_bundle,
        temperature=0.3,
        max_tokens=500,
        timeout=30,
    )
    if api_key
    else None
)

SYSTEM_PROMPT = """Ты — персональный помощник покупателя в продуктовом онлайн-магазине.
Твоя задача — анализировать историю покупок клиента и давать ему понятные,
дружелюбные рекомендации прямо в его личном кабинете.
Обращайся к клиенту на «вы», тепло и по-человечески.
Пиши кратко — не более 5–6 предложений."""


def get_user_history(user_id: int) -> list[dict]:
    return get_rows("GetUserHistory", user_id)


def build_products_text(rows: list[dict]) -> str:
    return "\n".join(
        f"{i}. {row['product_name']} — отдел: {row['department_rus']}, "
        f"категория: {row['aisle']}, заказов: {row['order_count']}"
        for i, row in enumerate(rows, start=1)
    )


def ask_gigachat(user_id: int, products_text: str) -> tuple[str, str]:
    if llm is None:
        raise RuntimeError("Ключ GIGA_KEY не задан.")

    user_prompt = f"""Вот список товаров, которые клиент покупает чаще всего:

{products_text}

Напишите клиенту короткий персональный анализ его покупок.
Начните с того, что вы заметили в его предпочтениях.
Дайте 1–2 дружеских совета — например, что стоит попробовать добавить
или на что обратить внимание. Пишите так, как будто клиент читает это
в своём личном кабинете."""
    reply = llm.invoke([SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=user_prompt)])
    if not isinstance(reply.content, str) or not reply.content.strip():
        raise ValueError(f"GigaChat не вернул текст для клиента {user_id}.")
    return user_prompt, reply.content.strip()
