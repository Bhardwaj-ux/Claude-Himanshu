from django.contrib import admin

from .models import Resume


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ("candidate", "original_filename", "uploaded_by", "created_at")
    search_fields = ("candidate__full_name", "original_filename")
