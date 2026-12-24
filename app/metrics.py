
APPODEAL_AD_COUNTERS = ["requests", "fills", "clicks", "impressions", "revenue", "views"]

def common_division_help(number, divisor, multiplier=1):
    if number is None or not divisor:
        return None
    return number * multiplier / divisor

def add_to_total(totals, key, value):
    if value is not None:
        totals[key] = totals.get(key, 0) + float(value)

def get_known_values(days, metric):
    return [day[metric] for day in days if day.get(metric) is not None]

def add_ad_rates(stats):
    stats["ctr"] = common_division_help(stats.get("clicks"), stats.get("impressions"), 100)
    stats["ecpm"] = common_division_help(stats.get("revenue"), stats.get("impressions"), 1000)
    stats["fillrate"] = common_division_help(stats.get("fills"), stats.get("requests"), 100)
    stats["display"] = common_division_help(stats.get("impressions"), stats.get("fills"), 100)

def add_day_rates(day):
    add_ad_rates(day)

    day["arpdau"] = common_division_help(day.get("revenue"), day.get("dau"))
    day["ads_per_user"] = common_division_help(day.get("impressions"), day.get("dau"))

def summarize(days):
    summary = {}

    for metric in APPODEAL_AD_COUNTERS + ["new_users"]:
        values = get_known_values(days, metric)

        if values:
            summary[metric] = sum(values)

    add_ad_rates(summary)

    # dau нельзя складывать, тк один человек играет в разные дни, поэтому берем среднее
    dau_values = get_known_values(days, "dau")

    if dau_values:
        summary["dau"] = sum(dau_values) / len(dau_values)
        summary["peak"] = max(dau_values)

    session_lengths = get_known_values(days, "seconds")
    if session_lengths:
        summary["seconds"] = sum(session_lengths) / len(session_lengths)

    matched_days = 0
    total_dau = 0
    total_revenue = 0
    total_impressions = 0

    for day in days:
        if day.get("dau") and day.get("revenue") is not None:
            matched_days += 1
            total_dau += day["dau"]
            total_revenue += day["revenue"]
            total_impressions += day["impressions"]

    summary["matched_days"] = matched_days
    summary["arpdau"] = common_division_help(total_revenue, total_dau)
    summary["ads_per_user"] = common_division_help(total_impressions, total_dau)

    return summary


def compare_periods(curr_days, prev_days):
    curr_summary = summarize(curr_days)
    prev_summary = summarize(prev_days)
    all_days = prev_days + curr_days

    changes = {}

    for metric, current_value in curr_summary.items():
        previous_value = prev_summary.get(metric)
        if current_value is None or not previous_value:
            continue

        daily_metric = None
        if metric == "peak":
            daily_metric = "dau"
        else:
            daily_metric = metric
            
        if len(get_known_values(all_days, daily_metric)) == len(all_days):
            changes[metric] = 100 * (current_value - previous_value) / abs(previous_value)

    return changes
