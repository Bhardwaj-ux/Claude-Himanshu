import os

from django.conf import settings
from django.http import JsonResponse


def healthz(request):
    """Zero-dependency health check.

    If this returns JSON, Vercel found your app, built it, and is routing
    requests to Django correctly — any other problem (login, dashboard, etc.)
    is inside the app, not the deployment. If *this* 404s or times out, the
    problem is upstream of Django entirely (Root Directory / entrypoint
    detection / build failure) — see README "Troubleshooting NOT_FOUND".

    Reports booleans only — never secret values.
    """
    return JsonResponse(
        {
            "status": "ok",
            "on_vercel": bool(os.getenv("VERCEL")) or bool(os.getenv("VERCEL_ENV")),
            "debug": settings.DEBUG,
            "secret_key_is_default": settings.SECRET_KEY.startswith("django-insecure-phase1"),
            "database_url_set": bool(os.getenv("DATABASE_URL", "").strip()),
            "using_sqlite": settings.DATABASES["default"]["ENGINE"].endswith("sqlite3"),
        }
    )
