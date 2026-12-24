from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app import config
from app.database import create_tables_if_needed
from app.pages import data_export, data_import, login, statistics
from app.templating import render_error

create_tables_if_needed()
app = FastAPI(title="Collapsion Sandbox dashboard")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(login.router)
app.include_router(statistics.router)
app.include_router(data_import.router)
app.include_router(data_export.router)

# КОММ
app.middleware("http")(login.check_access)
app.add_middleware(
    SessionMiddleware,
    secret_key=config.SESSION_KEY,
    same_site="strict",
    max_age=8 * 60 * 60 # 8 часов
)


@app.exception_handler(400)
async def show_bad_request(request, error):
    return render_error(request, 400, error.detail)


@app.exception_handler(404)
async def show_not_found(request, error):
    return render_error(request, 404, "This page does not exist")
