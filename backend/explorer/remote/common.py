"""Shared conversions for the principal adapters (dates, numbers, vocabularies)."""

from datetime import date, datetime

from django.utils import timezone


def parse_dt(value) -> datetime | None:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if timezone.is_naive(dt):
        dt = timezone.make_aware(dt)
    return dt


def iso(value) -> str | None:
    """Principal ISO date (any offset, microseconds) -> our local ISO, to the second."""
    dt = parse_dt(value)
    if dt is None:
        return None
    return timezone.localtime(dt).replace(microsecond=0).isoformat()


def local_day(value) -> date | None:
    dt = parse_dt(value)
    return None if dt is None else timezone.localtime(dt).date()


def now_iso() -> str:
    return timezone.localtime().replace(microsecond=0).isoformat()


def num(value):
    """47.0 -> 47, 47.25 -> 47.2 (as our services)."""
    if value is None:
        return None
    value = round(float(value), 1)
    return int(value) if value.is_integer() else value
