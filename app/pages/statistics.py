from app import analytics
from app.templating import render
from app.database import Session, ImportLog

from urllib.parse import urlencode

from fastapi import APIRouter, Request, HTTPException

router = APIRouter()


@router.get("/monetization")
def get_monetization(request: Request):
    data = get_report(request, "Monetization")

    data["main_metric"] = "revenue"
    data["chart_metrics"] = ["impressions", "ecpm"]
    data["card_metrics"] = ["impressions", "ecpm", "fillrate"]

    return render(request, "monetization.html", **data)

@router.get("/audience")
def get_audience(request: Request):
    data = get_report(request, "Audience")
    choose_audience_metrics(data)

    data["columns"] = get_table_columns(data)

    return render(request, "audience.html", **data)

@router.get("/")
def get_dashboard(request: Request):
    data = get_report(request, "Dashboard")

    if "revenue" in data["summary"]:
        data["chart_metrics"] = ["dau", "arpdau"]
        data["main_metric"] = "revenue"
        data["card_metrics"] = ["dau", "arpdau", "ecpm"]
    else:
        choose_audience_metrics(data)

    data["columns"] = get_table_columns(data)

    with Session() as session:
        data["recent_imports"] = (
            session.query(ImportLog)
            .order_by(ImportLog.id.desc())
            .limit(5)
            .all()
        )

    return render(request, "dashboard.html", **data)


def choose_audience_metrics(data):
    data["main_metric"] = "dau"

    if data["country"]:
        active_days = [day for day in data["rows"] if day.get("dau")]

        data["summary"]["active_days"] = len(active_days)
        data["chart_metrics"] = ["new_users"]
        data["card_metrics"] = ["new_users", "peak", "active_days"]
    else:
        data["card_metrics"] = ["new_users", "peak", "seconds"]
        data["chart_metrics"] = ["new_users", "seconds"]

def get_report(request, page):
    try:
        with Session() as session:
            data = analytics.report(session, request.query_params, page)
    except:
        raise HTTPException(400, "Invalid filter or period") from None

    data["full_query"] = urlencode({
        "start": data["start"], "end": data["end"], "country": data["country"], "ad_type": data["ad_type"]
    })

    data["filters_query"] = urlencode({"country": data["country"], "ad_type": data["ad_type"]})
    data["quick_periods"] = analytics.QUICK_PERIODS_IN_DAYS

    return data

def get_table_columns(data):
    if data["page"] == "Audience" or (
        data["page"] == "Dashboard" and "revenue" not in data["summary"]
    ):
        if data["country"]:
            return ["day", "dau", "new_users"]
        return analytics.PAGE_COLUMNS["Audience"]
    
    return data["columns"]
