"""
Data model for a smart home.

Rooms contain Devices. A Device has an on/off state and an optional numeric
"value" whose meaning depends on its type (brightness % for a light, target
°C for a thermostat). Schedules automate devices — "turn the porch light ON at
18:00 on weekdays" — and are applied by automation/scheduler.py.
"""

from django.core.exceptions import ValidationError
from django.db import models


class Room(models.Model):
    name = models.CharField(max_length=60, unique=True)

    def __str__(self):
        return self.name


class Device(models.Model):
    class Type(models.TextChoices):
        LIGHT = "light", "Light"
        THERMOSTAT = "thermostat", "Thermostat"
        FAN = "fan", "Fan"
        LOCK = "lock", "Door Lock"
        CAMERA = "camera", "Security Camera"

    # Valid value range per type: (min, max, unit). Types not listed take no value.
    VALUE_RANGES = {
        Type.LIGHT: (0, 100, "%"),
        Type.THERMOSTAT: (16, 30, "°C"),
        Type.FAN: (0, 3, "speed"),
    }

    name = models.CharField(max_length=80)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="devices")
    device_type = models.CharField(max_length=12, choices=Type.choices)
    is_on = models.BooleanField(default=False)
    value = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["room__name", "name"]

    def __str__(self):
        return f"{self.name} ({self.get_device_type_display()})"

    @property
    def unit(self) -> str:
        rng = self.VALUE_RANGES.get(self.device_type)
        return rng[2] if rng else ""

    @property
    def supports_value(self) -> bool:
        return self.device_type in self.VALUE_RANGES

    def clean(self):
        rng = self.VALUE_RANGES.get(self.device_type)
        if rng and not (rng[0] <= self.value <= rng[1]):
            raise ValidationError(
                f"{self.get_device_type_display()} value must be between "
                f"{rng[0]} and {rng[1]} {rng[2]}."
            )

    def set_value(self, value: int):
        """Clamp `value` into the valid range for this device type and save."""
        rng = self.VALUE_RANGES.get(self.device_type)
        if rng:
            value = max(rng[0], min(rng[1], value))
            self.value = value
            self.save(update_fields=["value", "updated_at"])

    def toggle(self):
        self.is_on = not self.is_on
        self.save(update_fields=["is_on", "updated_at"])


class Schedule(models.Model):
    class Action(models.TextChoices):
        ON = "on", "Turn ON"
        OFF = "off", "Turn OFF"

    DAY_CHOICES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name="schedules")
    action = models.CharField(max_length=3, choices=Action.choices)
    at_time = models.TimeField(help_text="Time of day to run, e.g. 18:00")
    # Comma-separated day abbreviations, e.g. "Mon,Tue,Wed". Blank = every day.
    days = models.CharField(max_length=40, blank=True, default="")
    enabled = models.BooleanField(default=True)

    class Meta:
        ordering = ["at_time"]

    def __str__(self):
        when = self.days or "Every day"
        return f"{self.get_action_display()} {self.device.name} @ {self.at_time} ({when})"

    def runs_on(self, weekday_index: int) -> bool:
        """weekday_index: Monday=0 .. Sunday=6 (matches datetime.weekday())."""
        if not self.days:
            return True
        active = {d.strip() for d in self.days.split(",") if d.strip()}
        return self.DAY_CHOICES[weekday_index] in active
