from django.urls import path
from . import views


urlpatterns = [
    # Job Board (public)
    path("", views.job_board_list, name="job_board_list"),
    path("<int:pk>/", views.job_board_detail, name="job_board_detail"),
    path("apply/<int:pk>/", views.apply_job, name="apply_job"),
    path("my-applications/", views.my_applications, name="my_applications"),

    # Employer job management
    path("post/", views.post_job, name="post_job"),
    path("my-jobs/", views.my_jobs, name="my_jobs"),
    path("<int:pk>/edit/", views.edit_job, name="edit_job"),
    path("<int:pk>/delete/", views.delete_job, name="delete_job"),
    path("<int:pk>/toggle/", views.toggle_job, name="toggle_job"),
    path("<int:pk>/applicants/", views.job_applicants, name="job_applicants"),

    # Legacy personal job tracking (Job model)
    path("applications/", views.job_list, name="job_list"),
    path("applications/add/", views.job_create, name="job_create"),
    path("applications/<int:id>/edit/", views.job_update, name="job_update"),
    path("applications/<int:id>/delete/", views.job_delete, name="job_delete"),

    # Dashboards
    path("dashboard/", views.dashboard, name="dashboard"),

    # Profile
    path("profile/", views.profile, name="profile"),
]