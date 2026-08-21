from django.contrib import admin
from .models import Job, JobPosting, Application, Profile


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ("company", "job_title", "location", "salary", "status", "applied_date")
    list_filter = ("status", "applied_date")
    search_fields = ("company", "job_title", "location")
    ordering = ("-created_at",)
    date_hierarchy = "applied_date"


@admin.register(JobPosting)
class JobPostingAdmin(admin.ModelAdmin):
    list_display = ("title", "company", "location", "employer", "is_active", "posted_at")
    list_filter = ("is_active", "company")
    search_fields = ("title", "company", "location")
    ordering = ("-posted_at",)
    date_hierarchy = "posted_at"


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("job", "applicant", "status", "applied_at")
    list_filter = ("status", "applied_at")
    search_fields = ("job__title", "job__company", "applicant__username", "applicant__email")
    ordering = ("-applied_at",)
    date_hierarchy = "applied_at"


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "phone", "location", "contact_email", "company_name", "contact_phone", "created_at")
    list_filter = ("role",)
    search_fields = ("user__username", "user__email", "company_name")
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
