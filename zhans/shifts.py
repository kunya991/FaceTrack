"""Elapsed time between two shift events. No database or Django dependency."""
from datetime import datetime, timedelta, timezone


def shift_duration(start: datetime, end: datetime | None = None) -> timedelta | None:
    """Return None for an open shift. Use actual dates, including after midnight."""
    if not isinstance(start, datetime):
        raise TypeError("Начало смены должно быть datetime")
    if end is None:
        return None
    if not isinstance(end, datetime):
        raise TypeError("Конец смены должен быть datetime или None")

    aware = start.utcoffset() is not None
    if aware != (end.utcoffset() is not None):
        raise ValueError("Укажите часовой пояс для обеих дат или ни для одной")
    if aware:
        start = start.astimezone(timezone.utc)
        end = end.astimezone(timezone.utc)
    if end < start:
        raise ValueError("Конец смены раньше начала")
    return end - start
