LABELS = {
    "day": "Date",
    "dau": "DAU",
    "peak": "Peak DAU",
    "new_users": "New users",
    "active_days": "Days with activity",
    "seconds": "Session length",
    "revenue": "Ad revenue",
    "requests": "Requests",
    "fills": "Fills",
    "impressions": "Impressions",
    "clicks": "Clicks",
    "views": "Views",
    "ecpm": "eCPM",
    "ctr": "CTR",
    "fillrate": "Fill rate",
    "display": "Display rate",
    "arpdau": "Ad ARPDAU",
    "ads_per_user": "Ads per DAU",
}


# универсальная функция форматирования в зависимости от типа метрики
def format_metric(value, metric):
    if value is None:
        return "-"
    
    if metric == "day":
        return value
    
    if metric == "seconds":
        minutes, seconds = round(value) // 60, round(value) % 60
        return f"{minutes}:{seconds:02d}"
    
    if metric in ["revenue", "ecpm", "arpdau"]:
        return format_money(value, metric)
    
    if metric in ["ctr", "fillrate", "display"]:
        return f"{value:.2f}%"
    
    if metric == "ads_per_user":
        return f"{value:.2f}"
    
    return f"{value:,.0f}"

def format_money(value, metric):
    return f"${value:,.5f}"
