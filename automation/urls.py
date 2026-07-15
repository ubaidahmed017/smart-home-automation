from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("device/<int:pk>/toggle/", views.toggle_device, name="toggle_device"),
    path("device/<int:pk>/value/", views.set_value, name="set_value"),
    path("run-schedules/", views.run_schedules, name="run_schedules"),
]
