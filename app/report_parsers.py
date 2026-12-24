import re
import io
import csv
from datetime import date
from decimal import Decimal


#############################
# проверка отдельных значений


def read_country(value):
    if not re.fullmatch("[A-Za-z]{2}", value):
        raise ValueError("A country code must have two letters!")
    
    return value.upper()

def read_whole_number(value):
    if not re.fullmatch("[0-9]{1,15}", str(value)):
        raise ValueError("Expected a whole number!!!")
    
    return int(value)

def read_seconds(value):
    seconds = float(value)

    if seconds < 0:
        raise ValueError("Session length must be zero or more.")
    
    return seconds


##################################№
# GameAnalytics CSV


def parse_csv(content):
    text = content.decode("utf-8-sig")
    lines = csv.reader(io.StringIO(text), strict=True)
    header = next(lines, [])
    metric, countries = read_csv_header(header)

    records = []
    for line in lines:
        if not line or line[0] == "Wgt. Mean":
            continue

        if len(line) != len(header):
            raise ValueError("A line has a wrong number of columns!!!")

        day = date.fromisoformat(line[0])
        values = line[1:]

        if metric == "Playtime":
            records.append({"day": day, "seconds": read_seconds(values[0])})
        else:
            records.extend(read_country_values(day, metric, countries, values))

    return metric, records

# определяет тип метрики и список стран по первой строке
def read_csv_header(header):
    if len(header) < 2 or header[0] != "Date":
        raise ValueError("The first column must be Date!")
    
    if header == ["Date", "Playtime per session"]:
        return "Playtime", []

    metric = None
    countries = []
    for column in header[1:]:
        column_metric, country = column.rsplit(" ", 1)
        if metric is None:
            metric = column_metric
        if metric not in ("DAU", "New Users") or column_metric != metric:
            raise ValueError("The file must contain either DAU or New Users")
        countries.append(read_country(country))

    return metric, countries

def read_country_values(day, metric, countries, values):
    field = "dau" if metric == "DAU" else "new_users"
    records = []

    for country, value in zip(countries, values):
        if value.strip():
            records.append({"day": day, "country": country, field: read_whole_number(value)})

    return records


####################################
# Appodeal JSON

def parse_ads(report):
    if not isinstance(report, dict) or report.get("code") != 0:
        raise ValueError("This is not an Appodeal report")
    
    if not isinstance(report.get("data"), list):
        raise ValueError("The report has no data list!")

    return [read_ad_record(item) for item in report["data"]]

def read_ad_record(item):
    views = item.get("views")
    if views is not None:
        views = read_whole_number(views)

    return {
        "day": date.fromisoformat(item["date"]),
        "country": read_country(item["country_code"]),
        "ad_type": item["ad_type"].strip(),
        "requests": read_whole_number(item["requests"]),
        "fills": read_whole_number(item["fills"]),
        "impressions": read_whole_number(item["impressions"]),
        "clicks": read_whole_number(item["clicks"]),
        "views": views,
        "revenue": Decimal(str(item["revenue"])),
    }
