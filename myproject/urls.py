from django.contrib import admin
from django.urls import include, path
from django.contrib.auth import views as auth_views
from django.views.static import serve
from jobs import views as jobs_views
from django.conf import settings


urlpatterns = [
    path("", jobs_views.home, name="home"),
    path("admin/", admin.site.urls),
    path("jobs/", include("jobs.urls")),
    path("dashboard/", jobs_views.dashboard, name="dashboard"),
    path("employer/dashboard/", jobs_views.employer_dashboard, name="employer_dashboard"),
    path("profile/", jobs_views.profile, name="profile"),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", jobs_views.logout_view, name="logout"),
    path("register/", jobs_views.register, name="register"),
    # Serve uploaded media files in production (Render) as well as development
    path("media/<path:path>", serve, {"document_root": settings.MEDIA_ROOT}),
]