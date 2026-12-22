from datetime import datetime, timedelta, timezone
from unittest import TestCase
from zoneinfo import ZoneInfo

from zhans.shifts import shift_duration


class ShiftTests(TestCase):
    start = datetime(2026, 12, 20, 9)

    def test_regular(self):
        self.assertEqual(shift_duration(self.start, self.start.replace(hour=17, minute=30)),
                         timedelta(hours=8, minutes=30))

    def test_zero(self):
        self.assertEqual(shift_duration(self.start, self.start), timedelta(0))

    def test_reverse(self):
        with self.assertRaises(ValueError):
            shift_duration(self.start, self.start.replace(hour=8))

    def test_open(self):
        self.assertIsNone(shift_duration(self.start))

    def test_overnight(self):
        self.assertEqual(shift_duration(self.start.replace(hour=22), datetime(2026, 12, 21, 6)),
                         timedelta(hours=8))

    def test_mixed_awareness(self):
        with self.assertRaises(ValueError):
            shift_duration(self.start, self.start.replace(tzinfo=timezone.utc))

    def test_clock_change(self):
        zone = ZoneInfo("America/New_York")
        start = datetime(2025, 11, 2, 1, 30, tzinfo=zone)
        self.assertEqual(shift_duration(start, start.replace(fold=1)), timedelta(hours=1))

    def test_invalid_types(self):
        with self.assertRaises(TypeError):
            shift_duration(None)
        with self.assertRaises(TypeError):
            shift_duration(self.start, "18:00")
