from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CandidateForm, CandidateSearchForm
from .models import Candidate


@login_required
def candidate_list(request):
    candidates = Candidate.objects.select_related("job").prefetch_related("skills")

    search_form = CandidateSearchForm(request.GET or None)
    if search_form.is_valid():
        query = search_form.cleaned_data.get("q")
        status = search_form.cleaned_data.get("status")

        if query:
            candidates = candidates.filter(
                Q(full_name__icontains=query)
                | Q(email__icontains=query)
                | Q(job__title__icontains=query)
                | Q(skills__name__icontains=query)
            ).distinct()

        if status:
            candidates = candidates.filter(status=status)

    return render(
        request,
        "applications/list.html",
        {"candidates": candidates, "search_form": search_form},
    )


@login_required
def candidate_create(request):
    if request.method == "POST":
        form = CandidateForm(request.POST)
        if form.is_valid():
            candidate = form.save(commit=False)
            candidate.created_by = request.user
            candidate.save()
            candidate.set_skills_from_text(form.cleaned_data.get("skills_text", ""))
            messages.success(request, f"{candidate.full_name} added.")
            return redirect("applications:detail", candidate_id=candidate.pk)
    else:
        form = CandidateForm()

    return render(request, "applications/form.html", {"form": form, "is_edit": False})


@login_required
def candidate_edit(request, candidate_id):
    candidate = get_object_or_404(Candidate, pk=candidate_id)

    if request.method == "POST":
        form = CandidateForm(request.POST, instance=candidate)
        if form.is_valid():
            form.save()
            messages.success(request, f"{candidate.full_name} updated.")
            return redirect("applications:detail", candidate_id=candidate.pk)
    else:
        form = CandidateForm(instance=candidate)

    return render(
        request,
        "applications/form.html",
        {"form": form, "is_edit": True, "candidate": candidate},
    )


@login_required
def candidate_detail(request, candidate_id):
    candidate = get_object_or_404(
        Candidate.objects.select_related("job").prefetch_related("skills", "resumes"),
        pk=candidate_id,
    )
    return render(
        request,
        "applications/detail.html",
        {
            "candidate": candidate,
            "status_choices": Candidate.Status.choices,
        },
    )


@login_required
@require_POST
def candidate_status_update(request, candidate_id):
    candidate = get_object_or_404(Candidate, pk=candidate_id)
    new_status = request.POST.get("status")

    if new_status in Candidate.Status.values:
        candidate.status = new_status
        candidate.save(update_fields=["status", "updated_at"])
        messages.success(request, f"Status updated to {candidate.get_status_display()}.")
    else:
        messages.error(request, "Invalid status.")

    return redirect("applications:detail", candidate_id=candidate.pk)
