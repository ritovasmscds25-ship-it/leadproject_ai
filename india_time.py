"""Use IST for buyers and stable UTC identifiers for reservations."""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
SLOT_KEY = "%Y-%m-%d %H:%M UTC"


def slot_label(key):
    start = datetime.strptime(key, SLOT_KEY).replace(tzinfo=timezone.utc)
    return start.astimezone(IST).strftime("%d %b %Y, %I:%M %p IST")
