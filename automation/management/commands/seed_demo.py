"""Populate a demo home with rooms, devices and a couple of schedules."""

from datetime import time

from django.core.management.base import BaseCommand

from automation.models import Device, Room, Schedule


class Command(BaseCommand):
    help = "Create demo rooms, devices and schedules."

    def handle(self, *args, **options):
        Schedule.objects.all().delete()
        Device.objects.all().delete()
        Room.objects.all().delete()

        living = Room.objects.create(name="Living Room")
        bedroom = Room.objects.create(name="Bedroom")
        porch = Room.objects.create(name="Porch")

        lamp = Device.objects.create(name="Ceiling Light", room=living,
                                     device_type=Device.Type.LIGHT, is_on=True, value=70)
        Device.objects.create(name="Smart TV Fan", room=living,
                              device_type=Device.Type.FAN, value=2)
        ac = Device.objects.create(name="Air Conditioner", room=bedroom,
                                   device_type=Device.Type.THERMOSTAT, is_on=True, value=24)
        porch_light = Device.objects.create(name="Porch Light", room=porch,
                                            device_type=Device.Type.LIGHT)
        Device.objects.create(name="Front Door Lock", room=porch,
                              device_type=Device.Type.LOCK, is_on=True)
        Device.objects.create(name="Security Camera", room=porch,
                              device_type=Device.Type.CAMERA, is_on=True)

        Schedule.objects.create(device=porch_light, action=Schedule.Action.ON,
                                at_time=time(18, 0), days="Mon,Tue,Wed,Thu,Fri")
        Schedule.objects.create(device=lamp, action=Schedule.Action.OFF,
                                at_time=time(23, 30), days="")
        Schedule.objects.create(device=ac, action=Schedule.Action.OFF,
                                at_time=time(7, 0), days="")

        self.stdout.write(self.style.SUCCESS(
            "Seeded 3 rooms, 6 devices and 3 schedules. Run the server and visit /"))
