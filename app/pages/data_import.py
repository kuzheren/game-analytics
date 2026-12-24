from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import RedirectResponse

from datetime import date, timedelta

from app import appodeal, importer
from app.database import ImportLog, Session
from app.importer import ImportResult
from app.templating import render

router = APIRouter()

@router.get("/import")
def show_import_page(request: Request):
    today = date.today()

    return render(
        request,
        "import.html",
        page="Data import",
        start=today-timedelta(days=3),
        today=today,

        messages=request.session.pop("messages", []),
    )


@router.post("/import/gameanalytics")
def import_from_gameanalytics(request: Request, files: list[UploadFile] = File(...)):
    results = [importer.import_data("GameAnalytics", f.file.read()) for f in files]

    return show_results(request, results)

@router.post("/import/json")
def import_from_appodeal(request: Request, f: UploadFile = File(...)):
    result = importer.import_data("Appodeal JSON", f.file.read())

    return show_results(request, [result])

@router.post("/import/appodeal")
def import_from_appodeal_api(request: Request, start: date = Form(...), end: date = Form(...)):
    number_of_days = (end - start).days + 1

    if end > date.today() or (number_of_days < 1 or number_of_days > 31):
        message = "Allowed range: [1, 31], not later than today. try again"

        return show_results(request, [ImportResult(False, message)])

    try:
        report = appodeal.fetch(start, end)
    except appodeal.ReportError as error:
        result = importer.save_failure("Appodeal API", str(error))
    else:
        result = importer.import_data("Appodeal API", report)

    return show_results(request, [result])

@router.get("/history")
def get_history(request: Request):
    with Session() as session:
        logs = session.query(ImportLog).order_by(ImportLog.id.desc()).all()

    return render(request, "history.html", page="Import history", logs=logs)

@router.get("/history/{log_id}")
def show_one_import(request: Request, log_id: int):
    with Session() as session:
        log = session.get(ImportLog, log_id)

    if log is None:
        raise HTTPException(404)
    
    return render(request, "history.html", page="Import history", logs=[log], show_back_button=True)

def show_results(request, results):
    messages = []

    for result in results:
        messages.append({"success": result.success, "text": result.message})

    request.session["messages"] = messages

    return RedirectResponse("/import", status_code=303)
