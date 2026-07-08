from django.urls import path

from . import views

app_name = "resumes"

urlpatterns = [
    path("upload/", views.resume_upload, name="upload"),
]
