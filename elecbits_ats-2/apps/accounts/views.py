from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import LoginForm, UserPreferencesForm


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:index")

    form = LoginForm(request.POST or None, request=request)

    if request.method == "POST" and form.is_valid():
        auth_login(request, form.get_user())
        next_url = request.POST.get("next") or request.GET.get("next")
        return redirect(next_url or "dashboard:index")

    return render(request, "accounts/login.html", {"form": form})


@require_http_methods(["POST"])
@login_required
def logout_view(request):
    auth_logout(request)
    messages.info(request, "You've been logged out.")
    return redirect("accounts:login")


@login_required
@require_http_methods(["GET", "POST"])
def settings_view(request):
    if request.method == "POST":
        form = UserPreferencesForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Settings updated.")
            return redirect("accounts:settings")
    else:
        form = UserPreferencesForm(instance=request.user)

    return render(request, "accounts/settings.html", {"form": form})
