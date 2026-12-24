# Game Analytics Dashboard

Локальная панель статистики Collapsion Sandbox. FastAPI отдаёт HTML через Jinja2. SQLAlchemy хранит показатели в SQLite. Приложение использует GameAnalytics и Appodeal. Исследование Google Play находится отдельно в `analysis/`.

## Запуск в Windows

Для первого запуска на новом компьютере с Python 3.10 выполните в PowerShell из корня проекта

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

В `.env` задайте пароль DASHBOARD_PASSWORD. Для синхронизации укажите APPODEAL_API_KEY, APPODEAL_USER_ID и APPODEAL_APP_KEY одной игры. Приложение рассчитано на одного пользователя на локальном компьютере. Пароль хранится в локальном файле в открытом виде. При перезапуске сервера нужно снова войти.

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app
```

Откройте [локальную панель](http://127.0.0.1:8000). Данные сохраняются в `instance/dashboard.db`. Файлы `.env` и `instance/` исключены из Git.

## Импорт

1. В Data import загрузите CSV из GameAnalytics Explore в UTF-8. Поддерживаются Date с колонками DAU RU, DAU US и аналогичными кодами стран, New Users по странам и общий Playtime per session в секундах. Загружайте отчёты только одной игры.
2. Для Appodeal выберите даты и нажмите Fetch report. Альтернатива для работы без сети — полный JSON из output_result с группировками date, country, banner_type. В интерфейсе ограничение на запрос составляет 31 день.
3. Для загрузки за несколько месяцев из PowerShell можно использовать команду ниже. При сетевой ошибке уже загруженные интервалы сохраняются.

```powershell
.\.venv\Scripts\python.exe -m app.sync 2026-08-01 2026-12-23
```

Повторная загрузка обновляет совпадающие ключи. Пропущенные строки и пустые значения не удаляют данные. Проверяйте период и полноту отчётов в Import history. Для сверки часовых поясов используйте настройки кабинетов. Даты обрабатываются как в выгрузках, доход отображается в USD без пересчёта.

## Расчёты

Средний DAU учитывает только дни с наблюдениями и страны из экспорта. Средняя длительность сессии за период рассчитана как среднее дневных значений без весов. Ad ARPDAU равен сумме дохода, делённой на сумму DAU на совпадающих датах с положительным DAU. Охват стран в источниках может различаться. Для проверки конкретного рынка используйте фильтр страны. eCPM вычисляется по суммарному доходу и показам. Изменения показываются при наличии данных за оба полных периода и ненулевой базе сравнения.

После входа доступны JSON по адресам `/api/summary` и `/api/daily`. Пример фильтра — `?start=2026-12-01&end=2026-12-15&country=RU`. Даты включены. В экспорте CSV длительность указана в секундах.

## Тесты

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Интерфейс

Использованы адаптированные шаблоны Dashboard, Lock, Forms и Transactions из [Volt от Themesberg](https://github.com/themesberg/volt-bootstrap-5-dashboard/tree/733061d47060d761254df349b17e2abd02de6c74), Bootstrap 5.1.3, Chartist 0.11.4, Chartist Plugin Tooltips и Inter. Стили собраны из SCSS Volt. Вместо отдельного виджета выбора даты используются поля браузера. Лицензии и готовые ресурсы находятся в `app/static/`.

## Данные

| Файл | Что внутри | Источник |
|---|---|---|
| `nalysis/data/games.csv` | 2347 игр из Google Play: установки, рейтинг, жанр, разработчик и др. | Google Play (`google-play-scraper`), собрано 07.01.2026 |
| `nalysis/data/search_hits.csv` | выдача поиска по 204 запросам | Google Play |
| `nalysis/data/market.csv` | показатели рынка мобильных игр | AppBrain, 42matters, Newzoo, Sensor Tower и др. |
| `nalysis/data/tools.csv` | сравнение инструментов аналитики | официальные сайты сервисов |
