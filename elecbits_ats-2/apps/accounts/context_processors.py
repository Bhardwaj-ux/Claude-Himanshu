def user_preferences(request):
    """Expose theme + display name to every template.

    base.html reads:
      - user_preferences.theme  (on the <html data-theme=...> tag)
      - display_name            (in the topbar)
    """
    user = getattr(request, "user", None)

    if user is not None and user.is_authenticated:
        return {
            "user_preferences": {"theme": user.theme},
            "display_name": user.preferred_name,
        }

    return {
        "user_preferences": {"theme": "system"},
        "display_name": "",
    }
