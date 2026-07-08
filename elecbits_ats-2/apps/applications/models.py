from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel
from apps.jobs.models import Job


class Skill(models.Model):
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Candidate(TimeStampedModel):
    class Status(models.TextChoices):
        RAW_RECEIVED = "raw_received", "Raw received"
        UNDER_REVIEW = "under_review", "Under review"
        INTERVIEW = "interview", "Interview"
        SHORTLISTED = "shortlisted", "Shortlisted"
        HIRED = "hired", "Hired"
        REJECTED = "rejected", "Rejected"

    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    job = models.ForeignKey(
        Job, null=True, blank=True, on_delete=models.SET_NULL, related_name="candidates"
    )
    skills = models.ManyToManyField(Skill, blank=True, related_name="candidates")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RAW_RECEIVED)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="candidates_added",
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.full_name

    @staticmethod
    def parse_skill_names(raw_text):
        """Turn a comma-separated string into a clean list of skill names."""
        if not raw_text:
            return []
        seen = []
        for chunk in raw_text.split(","):
            name = chunk.strip()
            if name and name.lower() not in [s.lower() for s in seen]:
                seen.append(name)
        return seen

    def set_skills_from_text(self, raw_text):
        names = self.parse_skill_names(raw_text)
        skill_objs = [Skill.objects.get_or_create(name=name)[0] for name in names]
        self.skills.set(skill_objs)

    @property
    def skills_display(self):
        return ", ".join(self.skills.values_list("name", flat=True))
