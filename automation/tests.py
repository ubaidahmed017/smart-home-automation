"""Tests for value clamping, schedule day-matching, and the automation engine."""

from datetime import datetime, time

from django.test import TestCase

from .models import Device, Room, Schedule
from .scheduler import apply_due_schedules


class DeviceTests(TestCase):
    def setUp(self):
        self.room = Room.objects.create(name="Living Room")

    def test_toggle_flips_state(self):
        d = Device.objects.create(name="Lamp", room=self.room, device_type=Device.Type.LIGHT)
        self.assertFalse(d.is_on)
        d.toggle()
        self.assertTrue(d.is_on)

    def test_set_value_clamps_to_range(self):
        light = Device.objects.create(name="Lamp", room=self.room, device_type=Device.Type.LIGHT)
        light.set_value(150)                 # brightness max is 100
        self.assertEqual(light.value, 100)
        light.set_value(-10)
        self.assertEqual(light.value, 0)

    def test_thermostat_range(self):
        ac = Device.objects.create(name="AC", room=self.room, device_type=Device.Type.THERMOSTAT)
        ac.set_value(40)                     # thermostat max is 30
        self.assertEqual(ac.value, 30)


class ScheduleTests(TestCase):
    def setUp(self):
        self.room = Room.objects.create(name="Porch")
        self.light = Device.objects.create(name="Porch Light", room=self.room,
                                           device_type=Device.Type.LIGHT, is_on=False)

    def test_runs_on_specific_days(self):
        s = Schedule.objects.create(device=self.light, action=Schedule.Action.ON,
                                    at_time=time(18, 0), days="Mon,Tue")
        self.assertTrue(s.runs_on(0))    # Monday
        self.assertFalse(s.runs_on(2))   # Wednesday

    def test_engine_turns_device_on_at_due_time(self):
        Schedule.objects.create(device=self.light, action=Schedule.Action.ON,
                                at_time=time(18, 0), days="")   # every day
        # A Monday at 18:00 -> the light should switch on.
        applied = apply_due_schedules(datetime(2026, 7, 13, 18, 0))
        self.light.refresh_from_db()
        self.assertTrue(self.light.is_on)
        self.assertEqual(len(applied), 1)

    def test_engine_ignores_non_due_time(self):
        Schedule.objects.create(device=self.light, action=Schedule.Action.ON,
                                at_time=time(18, 0), days="")
        applied = apply_due_schedules(datetime(2026, 7, 13, 9, 0))  # 09:00, not due
        self.light.refresh_from_db()
        self.assertFalse(self.light.is_on)
        self.assertEqual(applied, [])
