from dataclasses import dataclass
from datetime import datetime, time, timezone


@dataclass(frozen=True)
class OfficeHours:
    open: time
    close: time
    tz: timezone = timezone.utc

    def contains(self, start_at: datetime, end_at: datetime) -> bool:
        """Return True if both datetimes fall within office hours on their dates."""
        start_at = start_at.astimezone(self.tz)
        end_at = end_at.astimezone(self.tz)
        return self._time_in_hours(start_at.time()) and self._time_in_hours(
            end_at.time()
        )

    def _time_in_hours(self, t: time) -> bool:
        return self.open <= t <= self.close


DEFAULT_OFFICE_HOURS = OfficeHours(open=time(8, 0), close=time(18, 0))
