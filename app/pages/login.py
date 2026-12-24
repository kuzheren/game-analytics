from app.templating import render
from app import config

from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse

router = APIRouter()


async def check_access(request: Request, open_page):
    url_path = request.url.path

    public = url_path.startswith("/static/") or url_path == "/login"
    if not public and not request.session.get("authenticated"):
        return RedirectResponse("/login", status_code=303)
    
    return await open_page(request)

@router.post("/login")
def login_post(request: Request, password: str = Form("")):
    if password != config.DASHBOARD_PASSWORD:
        return render(request, "login.html", status_code=401, page="Login", wrong_password=True)

    request.session.clear()
    request.session["authenticated"] = True

    return RedirectResponse("/", status_code=303)

@router.get("/login")
def get_login_page(request: Request):
    return render(request, "login.html", page="Sign in")

@router.post("/logout")
def logout_post(request: Request):
    request.session.clear()

    return RedirectResponse("/login", status_code=303)
