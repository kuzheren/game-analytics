import csv
import io

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response

from app.pages.statistics import get_report, get_table_columns

EXPORT_PAGES = {
    "dashboard": "Dashboard",
    "audience": "Audience",
    "monetization": "Monetization",
}


router = APIRouter()


@router.get("/api/summary")
def get_summary(request: Request):
    return get_report(request, "Dashboard")["summary"]

@router.get("/api/daily")
def get_daily_stats(request: Request):
    return get_report(request, "Dashboard")["rows"]

@router.get("/export/{section}")
def export_csv(request: Request, section: str):
    if section not in EXPORT_PAGES:
        raise HTTPException(404)
    
    data = get_report(request, EXPORT_PAGES[section])
    columns = get_table_columns(data)

    csv_data = io.StringIO()
    writer = csv.writer(csv_data)
    writer.writerow(columns)

    for day in data["rows"]:
        writer.writerow([day.get(column) for column in columns])

    file_name = f"{section}-{data['end']}.csv"

    return Response(
        csv_data.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{file_name}"'},
    )
