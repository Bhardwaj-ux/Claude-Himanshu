from django.contrib import admin

from .models import Candidate, Skill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "job", "status", "created_at")
    list_filter = ("status", "job")
    search_fields = ("full_name", "email")
    filter_horizontal = ("skills",)
