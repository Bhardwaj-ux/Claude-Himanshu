from django import forms
from django.conf import settings

from apps.applications.models import Candidate

from .models import Resume

ALLOWED_EXTENSIONS = (".pdf", ".doc", ".docx")


class ResumeUploadForm(forms.ModelForm):
    candidate = forms.ModelChoiceField(
        queryset=Candidate.objects.all().order_by("full_name"),
        label="Candidate",
    )

    class Meta:
        model = Resume
        fields = ["candidate", "file"]

    def clean_file(self):
        file = self.cleaned_data["file"]

        if not file.name.lower().endswith(ALLOWED_EXTENSIONS):
            raise forms.ValidationError(
                f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
            )

        max_bytes = settings.MAX_RESUME_UPLOAD_MB * 1024 * 1024
        if file.size > max_bytes:
            raise forms.ValidationError(
                f"File is too large. Max size is {settings.MAX_RESUME_UPLOAD_MB} MB."
            )

        return file
