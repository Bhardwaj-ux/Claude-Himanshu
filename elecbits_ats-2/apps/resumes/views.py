from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ResumeUploadForm
from .models import Resume


@login_required
def resume_upload(request):
    initial = {}
    candidate_id = request.GET.get("candidate")
    if candidate_id:
        initial["candidate"] = candidate_id

    if request.method == "POST":
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.uploaded_by = request.user
            resume.save()
            messages.success(
                request, f"Resume uploaded for {resume.candidate.full_name}."
            )
            # Fixed: previously this didn't redirect anywhere useful.
            # Now it lands on the candidate's own page where the resume shows up.
            return redirect("applications:detail", candidate_id=resume.candidate_id)
    else:
        form = ResumeUploadForm(initial=initial)

    recent_resumes = Resume.objects.select_related("candidate").all()[:8]

    return render(
        request,
        "resumes/upload.html",
        {"form": form, "recent_resumes": recent_resumes},
    )
