import time

import requests
from dotenv import dotenv_values

BASE_URL = "https://api-services.appodeal.com/api/v2/"
REQUEST_TIMEOUT_SECONDS = 20
REPORT_TIMEOUT_SECONDS = 120
PAUSE_BETWEEN_CHECKS_SECONDS = 2

REPORT_READY_FLAG = "1" # как апподил показывает успех отчета


class ReportError(Exception):
    pass


def fetch(start, end):
    settings = dotenv_values(".env")
    api_key = settings.get("APPODEAL_API_KEY")
    user_id = settings.get("APPODEAL_USER_ID")
    app_key = settings.get("APPODEAL_APP_KEY")

    if not api_key or not user_id or not app_key:
        raise ReportError("Missing Appodeal credentials in .env!!!")

    task_id = start_report(api_key, user_id, app_key, start, end)
    task = {"api_key": api_key, "user_id": user_id, "task_id": task_id}
    wait_until_ready(task)

    return request_report("output_result", task)


def start_report(api_key, user_id, app_key, start, end):
    params = {
        "api_key": api_key,
        "user_id": user_id,
        "app[]": app_key,
        "date_from": start.isoformat(),
        "date_to": end.isoformat(),
        # "detalisation": так этот параметр называется в самом апподил
        "detalisation[]": ["date", "country", "banner_type"],
    }
    answer = request_report("stats_api", params)
    return answer["task_id"]


def wait_until_ready(task):
    deadline = time.monotonic() + REPORT_TIMEOUT_SECONDS

    while time.monotonic() < deadline:
        answer = request_report("check_status", task)

        if str(answer.get("task_status")) == REPORT_READY_FLAG:
            return
        
        time.sleep(PAUSE_BETWEEN_CHECKS_SECONDS)

    raise ReportError("Report timed out! Try shorter period")


def request_report(endpoint, params):
    try:
        response = requests.get(
            BASE_URL + endpoint,
            params=params,
            timeout=REQUEST_TIMEOUT_SECONDS,
            allow_redirects=False,
        )

        if response.status_code != 200:
            raise ReportError(f"Appodeal returned HTTP {response.status_code}.")
        
        answer = response.json()
    except requests.RequestException:
        raise ReportError(
            "Cannot reach Appodeal or read its response. Check your internet connection"
        )

    # апи апподил странное. оно возвращает равнозначно то code, то status, смотрим оба
    if "code" in answer:
        result_code = answer["code"]
    else:
        result_code = answer.get("status")

    if result_code != 0:
        raise ReportError("Appodeal rejected the request. Check your API keys")
    
    return answer
