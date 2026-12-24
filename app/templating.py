from fastapi.templating import Jinja2Templates
from app.formatting import LABELS, format_metric

# пункты бокового меню
MENU = [
    {"title": "Dashboard", "path": "/", "icon": "dashboard"},
    {"title": "Audience", "path": "/audience", "icon": "audience"},
    {"title": "Monetization", "path": "/monetization", "icon": "monetization"},
    {"title": "Data import", "path": "/import", "icon": "import"},
    {"title": "Import history", "path": "/history", "icon": "history"},
]

templates = Jinja2Templates(directory="app/templates")

templates.env.globals["labels"] = LABELS
templates.env.globals["menu"] = MENU
templates.env.filters["format_metric"] = format_metric

def render(request, template_name, status_code=200, **variables):
    return templates.TemplateResponse(
        request=request, name=template_name, context=variables, status_code=status_code
    )


def render_error(request, status_code, message):
    return render(
        request, "error.html", status_code, page="Error", error_code=status_code, message=message
    )
