from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.applications.models import Candidate
from apps.jobs.models import Job
from apps.resumes.models import Resume


@login_required
def index(request):
    context = {
        "total_jobs": Job.objects.count(),
        "open_jobs": Job.objects.filter(status=Job.Status.OPEN).count(),
        "total_candidates": Candidate.objects.count(),
        "total_resumes": Resume.objects.count(),
        "recent_candidates": Candidate.objects.select_related("job")
        .order_by("-created_at")[:6],
    }
    return render(request, "dashboard/index.html", context)
