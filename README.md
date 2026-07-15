# Home Automation System (Django)

A smart-home web app: control lights, thermostats, fans, locks and cameras from
a room-by-room dashboard, and automate them with time-based **schedules**
("turn the porch light ON at 18:00 on weekdays"). Device state, values and
schedules are stored in the database.

## Features

- Room-by-room **dashboard** showing each device's on/off state and value.
- Toggle any device on/off; set a value (brightness %, thermostat °C, fan speed)
  with **range clamping** per device type.
- Time + day **automation schedules**, applied by a deterministic engine.
- "Run due schedules now" button that demonstrates the cron behaviour.
- Django admin for rooms, devices and schedules.
- Unit tests for value clamping, day-matching and the scheduling engine.

## Architecture

```
smarthome/           project config
automation/
  models.py          Room, Device (type-aware value ranges), Schedule
  scheduler.py       apply_due_schedules(now) -> actions taken  (the engine)
  views.py           dashboard / toggle / set value / run schedules
  admin.py, urls.py
  tests.py           clamping, day-matching, engine tests
  management/commands/seed_demo.py
  templates/automation/
```

**Key design idea:** the automation engine takes the current time as a
parameter (`apply_due_schedules(now)`), so it's pure and testable — no hidden
dependency on the real clock. In production you'd call it every minute from cron
or Celery beat.

## Run

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py seed_demo         # demo rooms, devices, schedules
python manage.py createsuperuser   # optional, for /admin/
python manage.py runserver         # open http://127.0.0.1:8000/
```

## Tests

```bash
python manage.py test
```

## What I learned

- Modelling devices whose numeric value means different things per type, with
  validation/clamping centralised on the model.
- Writing a schedule engine as a **pure function of time** so it can be unit
  tested deterministically.
- Wiring a small but complete Django app: models, views, templates, admin,
  management command and tests.
