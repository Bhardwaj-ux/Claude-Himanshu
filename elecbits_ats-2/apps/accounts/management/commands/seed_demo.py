from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.models import Role, User
from apps.jobs.models import Job

DEFAULT_ROLES = [
    ("admin", "Admin", "Full administrative access"),
    ("recruiter", "Recruiter", "Can manage jobs and candidates"),
    ("reviewer", "Reviewer", "Can review candidates and update statuses"),
]

SAMPLE_JOBS = [
    ("Frontend Engineer", "Engineering", "Remote", Job.EmploymentType.FULL_TIME),
    ("HR Coordinator", "People Ops", "Delhi, IN", Job.EmploymentType.FULL_TIME),
    ("Sales Intern", "Sales", "Bengaluru, IN", Job.EmploymentType.INTERNSHIP),
]

ADMIN_EMAIL = "admin@xyz.com"
ADMIN_PASSWORD = "12345"


class Command(BaseCommand):
    help = (
        "Seeds default roles, the demo admin login, and a couple of sample "
        "job titles. Safe to run more than once (idempotent)."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--no-sample-jobs",
            action="store_true",
            help="Skip creating sample job titles.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        roles = {}
        for code, name, description in DEFAULT_ROLES:
            role, created = Role.objects.get_or_create(
                code=code, defaults={"name": name, "description": description}
            )
            roles[code] = role
            self.stdout.write(
                self.style.SUCCESS(f"Role '{name}'")
                if created
                else f"Role '{name}' already exists"
            )

        admin_user, created = User.objects.get_or_create(
            email=ADMIN_EMAIL,
            defaults={
                "is_staff": True,
                "is_superuser": True,
                "is_active": True,
                "display_name": "Admin",
                "role": roles["admin"],
            },
        )
        if created:
            admin_user.set_password(ADMIN_PASSWORD)
            admin_user.save()
            self.stdout.write(self.style.SUCCESS(f"Created admin login: {ADMIN_EMAIL}"))
        else:
            self.stdout.write(f"Admin user '{ADMIN_EMAIL}' already exists — left untouched.")

        if not options["no_sample_jobs"]:
            for title, department, location, employment_type in SAMPLE_JOBS:
                job, created = Job.objects.get_or_create(
                    title=title,
                    defaults={
                        "department": department,
                        "location": location,
                        "employment_type": employment_type,
                        "status": Job.Status.OPEN,
                        "created_by": admin_user,
                    },
                )
                if created:
                    self.stdout.write(self.style.SUCCESS(f"Sample job '{title}'"))

        self.stdout.write(self.style.WARNING(
            f"\nLogin with: {ADMIN_EMAIL} / {ADMIN_PASSWORD}\n"
            "This is a weak demo password — change it in Settings or Django admin "
            "before using this with real candidate data."
        ))
