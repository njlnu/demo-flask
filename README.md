# Практическая работа № 4. Создание и публикация аналитического веб-сервиса

Пользователь выбирает клиента по `user_id`. Loginom проверяет идентификатор методом `CheckUserId` и возвращает топ-10 товаров методом `GetUserHistory`. Flask показывает историю покупок, текст запроса к модели и рекомендацию GigaChat.

## Loginom

Пакет `instacart_ws_poptsov.lgp` опубликован на учебном сервере. Адреса и форматы запросов обоих методов доступны в [документации REST](https://edu.loginom.dev/lgi/rest/instacart_ws_poptsov/help). Для `user_id = 1` проверены 10 строк истории и одна строка в `CheckUserId`. Для `user_id = 2147483647` проверен пустой результат `CheckUserId`.

Откройте исходный `instacart_ws_fio.lgp` из архива, сохраните его как `instacart_ws_poptsov.lgp` и укажите файл `instacart_db.sqlite` из папки `datasets` учебного сервера. Для каждого метода создайте подмодель с входной переменной `user_id` целого типа и выходной таблицей `DataSet`. Передайте переменную в SQL-запрос соответствующего узла «База данных» и отключите автосинхронизацию портов подмодели по слайдам 27–29.

| Метод | Запрос | Результат |
| --- | --- | --- |
| `GetUserHistory` | [GetUserHistory.sql](loginom/GetUserHistory.sql) | Отсортированная таблица покупок. Компонентом «Фильтр строк» оставьте первые 10 строк. |
| `CheckUserId` | [CheckUserId.sql](loginom/CheckUserId.sql) | Одна строка `{ "user_id": 1 }` для клиента 1 или пустая таблица для неизвестного клиента. |

Выставьте обеим подмоделям модификатор доступа «Опубликованный». Опубликуйте пакет в разделе «Веб-сервисы» с уникальным именем. В `.env.example` уже указан адрес опубликованного `GetUserHistory`. Метод `CheckUserId` вызывается по тому же адресу пакета.

## Запуск в Windows

Из папки проекта выполните:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Заполните `LOGINOM_URL` и `GIGA_KEY` в `.env`. Для постоянной подписи сессий задайте случайный `SECRET_KEY`. Если для GigaChat нужен корневой сертификат, задайте путь к нему в `GIGACHAT_CA_BUNDLE` по [инструкции GigaChat](https://developers.sber.ru/docs/ru/gigachat/certificates).

```powershell
.\.venv\Scripts\python.exe app.py
```

На [локальной странице](http://127.0.0.1:8000) введите `1`, нажмите «Авторизоваться», затем «Запустить анализ». В ноутбуке [demo_rest_api.ipynb](demo_rest_api.ipynb) ту же цепочку можно проверить по шагам из Python. Для ноутбука нужны `pandas` и `ipykernel` в выбранном окружении Jupyter.

## Amvera и GitHub

Откройте [Instacart Demo](https://demo-flask-najlnu.waw0.amvera.tech/), введите `1` и запустите анализ. На странице появятся десять товаров, запрос к модели и рекомендация GigaChat. Для `2147483647` форма сообщает, что клиент не найден.

Для развёртывания загрузите исходники и папку `templates` в Amvera. Конфигурация `amvera.yml` задаёт порт `8000` и включает поддержку сертификатов для облачного Python-контейнера. Укажите `LOGINOM_URL` и секреты для запуска в разделе «Переменные» Amvera. В GitHub хранится образец [.env.example](.env.example).

[Рефлексия по практическому занятию](reflection4.md)
