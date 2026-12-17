"""Use IST for buyers and stable UTC identifiers for reservations."""
import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
SLOT_KEY = "%Y-%m-%d %H:%M UTC"


def slot_start(key):
    return datetime.strptime(key, SLOT_KEY).replace(tzinfo=timezone.utc)


def slot_label(key):
    return slot_start(key).astimezone(IST).strftime("%d %b %Y, %I:%M %p IST")


def local_message(body):
    # Old conversations may still contain UTC keys in the saved message text.
    return re.sub(r"\b\d{4}-\d\d-\d\d \d\d:\d\d UTC\b", lambda m: slot_label(m[0]), body)
