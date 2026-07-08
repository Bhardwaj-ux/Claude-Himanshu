from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import JobForm
from .models import Job


@login_required
def job_list(request):
    jobs = Job.objects.select_related("created_by").all()
    return render(request, "jobs/list.html", {"jobs": jobs})


@login_required
def job_create(request):
    if request.method == "POST":
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.created_by = request.user
            job.save()
            messages.success(request, f'Job "{job.title}" created.')
            return redirect("jobs:list")
    else:
        form = JobForm()

    return render(request, "jobs/form.html", {"form": form, "is_edit": False})


@login_required
def job_edit(request, job_id):
    job = get_object_or_404(Job, pk=job_id)

    if request.method == "POST":
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, f'Job "{job.title}" updated.')
            return redirect("jobs:list")
    else:
        form = JobForm(instance=job)

    return render(request, "jobs/form.html", {"form": form, "is_edit": True, "job": job})
