from django.contrib import admin

from .models import Device, Room, Schedule


class DeviceInline(admin.TabularInline):
    model = Device
    extra = 0


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ("name",)
    inlines = [DeviceInline]


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ("name", "room", "device_type", "is_on", "value", "updated_at")
    list_filter = ("device_type", "is_on", "room")


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ("device", "action", "at_time", "days", "enabled")
    list_filter = ("action", "enabled")
