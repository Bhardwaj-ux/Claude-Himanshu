from django import forms

from .models import Candidate


class CandidateForm(forms.ModelForm):
    skills_text = forms.CharField(
        label="Skills",
        required=False,
        help_text="Comma-separated, e.g. Python, Django, SQL",
        widget=forms.TextInput(attrs={"placeholder": "Python, Django, SQL"}),
    )

    class Meta:
        model = Candidate
        fields = ["full_name", "email", "phone", "job", "status", "notes"]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["skills_text"].initial = self.instance.skills_display

    def save(self, commit=True):
        candidate = super().save(commit=commit)
        if commit:
            candidate.set_skills_from_text(self.cleaned_data.get("skills_text", ""))
        return candidate


class CandidateSearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        label="",
        widget=forms.TextInput(
            attrs={"placeholder": "Search name, email, job, or skill\u2026"}
        ),
    )
    status = forms.ChoiceField(
        required=False,
        choices=[("", "All statuses")] + list(Candidate.Status.choices),
    )
