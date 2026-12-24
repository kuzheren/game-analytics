import secrets
from dotenv import dotenv_values

settings = dotenv_values(".env")

DASHBOARD_PASSWORD = settings.get("DASHBOARD_PASSWORD")
if not DASHBOARD_PASSWORD:
    raise RuntimeError("Set DASHBOARD_PASSWORD in .env!!!")

SESSION_KEY = secrets.token_hex(32)
