from datetime import date, timedelta

from sqlalchemy import func

from app.database import Ad, Audience, Playtime
from app.metrics import APPODEAL_AD_COUNTERS, add_day_rates, add_to_total, compare_periods, summarize

PAGE_TABLES = {
    "Dashboard": [Audience, Playtime, Ad],
    "Audience": [Audience, Playtime],
    "Monetization": [Ad],
}

PAGE_COLUMNS = {
    "Dashboard": ["day", "dau", "new_users", "revenue", "arpdau", "ecpm"],
    "Audience": ["day", "dau", "new_users", "seconds"],
    "Monetization": [
        "day", "revenue", "impressions", "ecpm", "fillrate", "ctr", "clicks", "requests", "fills", "views"
    ],
}

DEFAULT_PERIOD_DAYS = 30
QUICK_PERIODS_IN_DAYS = [7, 30, 90]
MAX_PERIOD_DAYS = 366

#######################################################
# Шаг 1

def report(session, params, page):
    start, end, length = period(params, find_last_day(session, page))
    country = params.get("country", "") # если пустая строка то все страны
    ad_type = params.get("ad_type", "") # если пустая строка то все типы рекламы

    previous_start = start - timedelta(days=length)
    audience_records = load_audience(session, previous_start, end, country)
    playtime_records = load_playtime(session, previous_start, end, country)
    ad_records = load_ads(session, previous_start, end, country, ad_type)

    num_of_days = length * 2
    all_days = build_days(previous_start, num_of_days, audience_records, playtime_records, ad_records)

    previous_days = all_days[:length]
    current_days = all_days[length:]

    current_audience = [record for record in audience_records if record.day >= start]
    current_ads = [record for record in ad_records if record.day >= start]

    if page == "Monetization":
        country_totals = total_by(current_ads, "country", "revenue")
    else:
        country_totals = total_by(current_audience, "country", "dau")

    # всё что нужно странице
    return {
        "page": page,

        "start": start,
        "end": end,
        "length": length,
        "country": country,
        "ad_type": ad_type,

        "all_countries": find_countries(session),
        "all_ad_types": find_ad_types(session),

        "rows": current_days,
        "columns": PAGE_COLUMNS[page],
        "summary": summarize(current_days),
        "changes": compare_periods(current_days, previous_days),
        "top_countries": find_top_countries(country_totals),
        "revenue_by_format": total_by(current_ads, "ad_type", "revenue"),
        "country_comparison": compare_countries(current_audience, current_ads),
    }

def period(params, last_day):
    days = int(params.get("days", DEFAULT_PERIOD_DAYS))

    if days not in QUICK_PERIODS_IN_DAYS:
        raise ValueError("Unknown quick period, supported only: " + str(QUICK_PERIODS_IN_DAYS))

    end = last_day
    if params.get("end"):
        end = date.fromisoformat(params["end"])

    start = end - timedelta(days=days - 1)
    if params.get("start"):
        start = date.fromisoformat(params["start"])

    length = (end - start).days + 1 # +1 тк оба крайних дня входят в период
    if length < 1 or length > MAX_PERIOD_DAYS:
        raise ValueError("The period is empty or too long. Max: " + str(MAX_PERIOD_DAYS))
    
    return start, end, length


def find_last_day(session, page):
    last_days = []
    for table in PAGE_TABLES[page]:
        last_day = session.query(func.max(table.day)).scalar()
        if last_day:
            last_days.append(last_day)

    if not last_days:
        return date.today()
    
    return max(last_days)


def find_countries(session):
    countries = set()

    for table in [Audience, Ad]:
        for row in session.query(table.country).distinct():
            countries.add(row.country)

    return sorted(countries)


def find_ad_types(session):
    rows = session.query(Ad.ad_type).distinct().order_by(Ad.ad_type)
    
    return [row.ad_type for row in rows]


#######################################################
# Шаг 2: чтение базы


def load_audience(session, start, end, country):
    query = session.query(Audience).filter(Audience.day.between(start, end))

    if country:
        query = query.filter_by(country=country)

    return query.all()


def load_playtime(session, start, end, country):
    if country:
        return []
    
    return session.query(Playtime).filter(Playtime.day.between(start, end)).all()


def load_ads(session, start, end, country, ad_type):
    query = session.query(Ad).filter(Ad.day.between(start, end))

    if country:
        query = query.filter_by(country=country)
        
    if ad_type:
        query = query.filter_by(ad_type=ad_type)

    return query.all()


#######################################################
# Шаг 3: показатели по дням


def build_days(first_day, number_of_days, audience_records, playtime_records, ad_records):
    days = {}
    for index in range(number_of_days):
        day = first_day + timedelta(days=index)
        days[day] = {"day": day.isoformat()}

    # Записей за один день много (страны, форматы рекламы), поэтому складываем их.
    for record in audience_records:
        add_to_total(days[record.day], "dau", record.dau)
        add_to_total(days[record.day], "new_users", record.new_users)

    for record in playtime_records:
        days[record.day]["seconds"] = record.seconds

    for record in ad_records:
        for counter in APPODEAL_AD_COUNTERS:
            add_to_total(days[record.day], counter, getattr(record, counter))

    for day in days.values():
        add_day_rates(day)

    return list(days.values())


#######################################################
# Шаг 4: страны и форматы рекламы


def total_by(records, group_field, value_field):
    totals = {}

    for record in records:
        add_to_total(totals, getattr(record, group_field), getattr(record, value_field))

    return totals


def find_top_countries(country_totals, limit=6):
    world_total = sum(country_totals.values())
    countries = sorted(country_totals, key=lambda country: country_totals[country], reverse=True)

    top = []
    for country in countries[:limit]:
        share = 0

        if world_total:
            share = 100 * country_totals[country] / world_total

        top.append({"country": country, "share": share})

    return top


def compare_countries(audience_records, ad_records):
    days_by_country = {}

    for record in audience_records:
        if record.dau is not None:
            country_days = days_by_country.setdefault(record.country, {})
            day = country_days.setdefault(record.day, {})
            add_to_total(day, "dau", record.dau)

    for record in ad_records:
        country_days = days_by_country.setdefault(record.country, {})
        day = country_days.setdefault(record.day, {})
        add_to_total(day, "revenue", record.revenue)
        add_to_total(day, "impressions", record.impressions)

    comparison = []
    for country, country_days in days_by_country.items():
        summary = summarize(list(country_days.values()))
        summary["country"] = country
        comparison.append(summary)

    comparison.sort(key=lambda summary: summary.get("revenue", 0), reverse=True)
    return comparison
