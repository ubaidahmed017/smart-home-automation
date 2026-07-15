"""
The automation engine.

`apply_due_schedules(now)` looks at every enabled schedule and, for those whose
time and day match `now`, sets the target device ON or OFF. It returns a list of
human-readable actions taken. Because it takes `now` as an argument, it is fully
deterministic and easy to unit-test (no reliance on the real clock).

In production you'd call this once a minute from a cron job or Celery beat task.
"""

from datetime import datetime
from typing import List

from .models import Schedule


def apply_due_schedules(now: datetime) -> List[str]:
    applied = []
    weekday = now.weekday()          # Monday=0 .. Sunday=6
    hh_mm = (now.hour, now.minute)

    for sched in Schedule.objects.filter(enabled=True).select_related("device"):
        if (sched.at_time.hour, sched.at_time.minute) != hh_mm:
            continue
        if not sched.runs_on(weekday):
            continue

        device = sched.device
        desired_on = sched.action == Schedule.Action.ON
        if device.is_on != desired_on:
            device.is_on = desired_on
            device.save(update_fields=["is_on", "updated_at"])
            applied.append(f"{sched.get_action_display()} {device.name}")

    return applied
