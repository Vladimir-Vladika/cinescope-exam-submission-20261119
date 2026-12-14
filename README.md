# CineScope — экзамены Coconut School

Один репозиторий с автотестами учебного стенда CineScope. Блок 4 содержит
Movies API и исправления по ревью. Блок 5 добавляет проверки контракта и
PostgreSQL. Блок 7 добавляет сценарий публикации отзыва через браузер.

## Настройка

Нужен Python 3.12 или новее. Из корня проекта в PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Если установлен Python 3.13, используйте `py -3.13`. На Linux/macOS используйте
`python3 -m venv .venv` и `.venv/bin/python`.

- Для `admin` заполните `ADMIN_EMAIL` и `ADMIN_PASSWORD` тестовой учётной
  записи с ролью `SUPER_ADMIN` либо задайте её `ADMIN_TOKEN`.
- Для `db` задайте `CINESCOPE_DB_DSN` для учебной базы `db_movies`.
  Формат строки подключения — `postgresql://user:password@host:port/db_movies`.
  Реквизиты стенда находятся в уроке «Работа с бд».
- Для `ui` нужны учётные данные супер-администратора для подготовки фильма
  и логин с паролем для входа через сайт. Можно задать отдельную тестовую
  учётную запись через `UI_EMAIL` и `UI_PASSWORD`. Если оба поля пусты, тест
  использует `ADMIN_EMAIL` и `ADMIN_PASSWORD`.
- `.env.example` содержит шаблон настроек. Рабочий `.env` игнорируется Git.

## Запуск

Команды ниже используют Python из активированного окружения.

```powershell
python -m pytest -m public
python -m pytest -m "api and not db"
python -m pytest -m db
python -m pytest -m api --junitxml=reports/api.xml --alluredir=reports/allure
```

Для просмотра Allure-результатов используйте Allure CLI
(`allure serve reports/allure`). Каталог `reports/` игнорируется Git.

Для UI-прогона установите headless Chromium. Здесь браузер устанавливается
в `.venv`, поэтому используйте то же значение `PLAYWRIGHT_BROWSERS_PATH`
при следующих запусках, включая конфигурацию PyCharm.

```powershell
$env:PLAYWRIGHT_BROWSERS_PATH = '0'
python -m playwright install --only-shell chromium
python -m pytest -m ui --alluredir=reports/ui-allure
python -m pytest --junitxml=reports/full.xml --alluredir=reports/full-allure
```

## Состав проекта

| Каталог | Назначение |
| --- | --- |
| `clients/`, `custom_requester/` | Клиенты Movies, Genres и Auth, общий HTTP-транспорт |
| `config/`, `utils/` | Настройки окружения и уникальные тестовые данные |
| `models/movies.py` | Pydantic-модели страницы выдачи, фильма и вложенного жанра |
| `tests/conftest.py` | Публичная и административная сессии, создание и очистка фильмов |
| `tests/api/` | CRUD, фильтры, пагинация, схема списка и проверка хранения в PostgreSQL |
| `pages/`, `tests/ui/` | Page Objects и браузерный сценарий публикации отзыва |

Каждый тест работает с собственной HTTP-сессией. Фикстуры создают фильмы с
уникальными именами и удаляют их через API, в том числе при падении проверки.
DB-сценарий создаёт фильм через API и проверяет его строку по ID в read-only
транзакции. Отчёт Allure показывает операции и результаты группами, без
паролей, токенов и тел запросов в шагах HTTP-транспорта.

UI-тест получает новый браузерный контекст и отдельный фильм. Вход, ввод
отзыва и выбор оценки выполняются через страницу. Тест сверяет текст и
оценку до и после перезагрузки. Очистка удаляет отзыв через API от имени
автора, затем удаляет фильм стандартной фикстурой.

## Экзамены

- Блок 4. Полнота первой страницы теперь сверяется с `count` и `pageSize`.
  Для созданных фильмов проверяются жанр, дата создания и начальный рейтинг.
  Для PATCH и DELETE удалённого фильма предусмотрены отдельные сценарии.
  [Экзамен](https://www.coconutschool.ru/courses/2/modules/45/lessons/506) · [Ревью](https://github.com/Vladimir-Vladika/cinescope-exam-submission-20261119/pull/1)
- Блок 5. Добавлены метки pytest и Allure, параметризация размеров страниц,
  Pydantic-валидация `GET /movies` и проверка сохранения фильма в PostgreSQL.
  [Экзамен](https://www.coconutschool.ru/courses/2/modules/55/lessons/660)
- Блок 7. UI-тест публикации отзыва через Page Objects со своими фикстурами,
  меткой `ui` и шагами Allure.
  [Экзамен](https://www.coconutschool.ru/courses/2/modules/53/lessons/651)

История прогонов и наблюдения по стенду находятся в [VALIDATION.md](VALIDATION.md).
