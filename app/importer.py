import json
import csv

from decimal import InvalidOperation

from dataclasses import dataclass

from sqlalchemy.dialects.sqlite import insert

from app.database import Ad, Audience, Session, Playtime, ImportLog
from app.report_parsers import parse_csv, parse_ads


SAVE_INFO_TABLE = {
    "DAU": {
        "table": Audience,
        "unique_fields": ["day", "country"],
        "import_field": "dau_import",
    },
    "New Users": {
        "table": Audience,
        "unique_fields": ["day", "country"],
        "import_field": "users_import",
    },
    "Ads": {
        "table": Ad,
        "unique_fields": ["day", "country", "ad_type"],
        "import_field": "import_id",
    },
    "Playtime": {
        "table": Playtime,
        "unique_fields": ["day"],
        "import_field": "import_id",
    }
}


@dataclass
class ImportResult:
    success: bool
    message: str
    is_empty: bool = False


def import_data(source, content):
    try:
        if source == "GameAnalytics":
            metric, records = parse_csv(content)
            source = f"GameAnalytics / {metric}"
        else:
            metric = "Ads"
            
            if isinstance(content, bytes):
                content = json.loads(content.decode("utf-8-sig"))
                
            records = parse_ads(content)

        if not records:
            result = save_failure(source, "The report has no observations!!!")
            result.is_empty = True
            return result

        save_report(source, metric, records)
    except (ValueError, KeyError, TypeError, AttributeError, OverflowError, InvalidOperation, csv.Error):
        return save_failure(source, "Invalid report!! Check columns, dates, values")
    
    return ImportResult(success=True, message=f"Success with {source} source! {len(records)} records saved")

def save_records(session, metric, records, log_id):
    rule = SAVE_INFO_TABLE[metric]

    for record in records:
        record[rule["import_field"]] = log_id

    statement = insert(rule["table"])

    fields_to_update = {}
    for field in records[0]:
        if field not in rule["unique_fields"]:
            fields_to_update[field] = statement.excluded[field]

    statement = statement.on_conflict_do_update(index_elements=rule["unique_fields"], set_=fields_to_update)
    session.execute(statement, records)

def save_report(source, metric, records):
    days = [record["day"] for record in records]

    with Session.begin() as session:
        log_entry = ImportLog(
            source=source,
            status="Success",
            count=len(records),
            detail=f"from {min(days)} to {max(days)}",
        )

        session.add(log_entry)
        session.flush()

        save_records(session, metric, records, log_entry.id)

def save_failure(source, message):
    with Session.begin() as session:
        session.add(ImportLog(source=source, status="Failed", detail=message))

    return ImportResult(success=False, message=message)
