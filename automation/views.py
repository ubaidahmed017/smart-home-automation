"""Views: dashboard, toggle a device, set a device value, run schedules now."""

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import Device, Room, Schedule
from .scheduler import apply_due_schedules


def dashboard(request):
    rooms = Room.objects.prefetch_related("devices").all()
    return render(request, "automation/dashboard.html", {
        "rooms": rooms,
        "schedules": Schedule.objects.select_related("device").all(),
    })


def toggle_device(request, pk):
    device = get_object_or_404(Device, pk=pk)
    if request.method == "POST":
        device.toggle()
        messages.success(request, f"{device.name} turned {'ON' if device.is_on else 'OFF'}.")
    return redirect("dashboard")


def set_value(request, pk):
    device = get_object_or_404(Device, pk=pk)
    if request.method == "POST" and device.supports_value:
        try:
            device.set_value(int(request.POST.get("value", device.value)))
            messages.success(request, f"{device.name} set to {device.value}{device.unit}.")
        except ValueError:
            messages.error(request, "Please enter a valid number.")
    return redirect("dashboard")


def run_schedules(request):
    """Manually trigger the automation engine (demo of the cron behaviour)."""
    if request.method == "POST":
        actions = apply_due_schedules(timezone.localtime())
        if actions:
            messages.success(request, "Applied: " + ", ".join(actions))
        else:
            messages.info(request, "No schedules were due right now.")
    return redirect("dashboard")
