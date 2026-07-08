from django.conf import settings
from django.db import models

from apps.applications.models import Candidate
from apps.core.models import TimeStampedModel


def resume_upload_path(instance, filename):
    return f"resumes/candidate_{instance.candidate_id}/{filename}"


class Resume(TimeStampedModel):
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name="resumes")
    file = models.FileField(upload_to=resume_upload_path)
    original_filename = models.CharField(max_length=255, blank=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="resumes_uploaded",
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.original_filename or self.file.name

    def save(self, *args, **kwargs):
        if not self.original_filename and self.file:
            self.original_filename = self.file.name
        super().save(*args, **kwargs)
