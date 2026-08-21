from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q, Count
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Job, Profile, JobPosting, Application
from .forms import JobForm, JobPostingForm, ApplicationForm, RegisterForm, UserForm, SeekerProfileForm, EmployerProfileForm


def home(request):
    # Statistics for home page (personal job tracking)
    total_count = Job.objects.count()
    applied_count = Job.objects.filter(status='Applied').count()
    interview_count = Job.objects.filter(status='Interview').count()
    selected_count = Job.objects.filter(status='Selected').count()
    recent_job = Job.objects.order_by('-created_at').first()

    context = {
        "total_count": total_count,
        "applied_count": applied_count,
        "interview_count": interview_count,
        "selected_count": selected_count,
        "recent_job": recent_job,
        "user": request.user,
    }
    return render(request, "jobs/home.html", context)


def job_list(request):
    query = request.GET.get('q', '')
    status = request.GET.get('status', '')
    sort = request.GET.get('sort', '')

    # Statistics (based on ALL jobs, ignoring filters)
    total_count = Job.objects.count()
    applied_count = Job.objects.filter(status='Applied').count()
    interview_count = Job.objects.filter(status='Interview').count()
    rejected_count = Job.objects.filter(status='Rejected').count()
    selected_count = Job.objects.filter(status='Selected').count()

    jobs = Job.objects.all()
    if query:
        jobs = jobs.filter(
            Q(company__icontains=query) |
            Q(job_title__icontains=query) |
            Q(location__icontains=query)
        )
    if status:
        jobs = jobs.filter(status=status)

    sort_map = {
        'newest': '-created_at',
        'oldest': 'created_at',
        'company': 'company',
    }
    order_field = sort_map.get(sort)
    if order_field:
        jobs = jobs.order_by(order_field)

    sort_choices = [
        ('', 'Default'),
        ('newest', 'Newest'),
        ('oldest', 'Oldest'),
        ('company', 'Company'),
    ]

    return render(request, "jobs/job_list.html", {
        "jobs": jobs,
        "query": query,
        "status": status,
        "sort": sort,
        "status_choices": Job.STATUS_CHOICES,
        "sort_choices": sort_choices,
        "total_count": total_count,
        "applied_count": applied_count,
        "interview_count": interview_count,
        "rejected_count": rejected_count,
        "selected_count": selected_count,
    })


def job_create(request):
    if request.method == "POST":
        form = JobForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("job_list")

    else:
        form = JobForm()

    return render(request, "jobs/job_form.html", {
        "form": form
    })
def job_update(request, id):
    job = Job.objects.get(id=id)

    if request.method == "POST":
        form = JobForm(request.POST, instance=job)

        if form.is_valid():
            form.save()
            return redirect("job_list")

    else:
        form = JobForm(instance=job)

    return render(request, "jobs/job_form.html", {
        "form": form
    })
def job_delete(request, id):
    job = get_object_or_404(Job, id=id)

    if request.method == "POST":
        job.delete()
        return redirect("job_list")

    return render(request, "jobs/job_confirm_delete.html", {
        "job": job
    })


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data.get("email", "")
            user.save()
            role = form.cleaned_data.get("role", "SEEKER")
            profile = Profile.objects.create(
                user=user,
                role=role,
                phone=form.cleaned_data.get("phone", ""),
                location=form.cleaned_data.get("location", ""),
                contact_email=form.cleaned_data.get("contact_email", ""),
                company_name=form.cleaned_data.get("company_name", ""),
                contact_phone=form.cleaned_data.get("employer_contact_phone", ""),
            )
            if role == "EMPLOYER":
                profile.contact_email = form.cleaned_data.get("employer_contact_email", "")
                profile.save()
            login(request, user)
            return redirect("home")
    else:
        form = RegisterForm()
    return render(request, "registration/register.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("home")


def job_board_list(request):
    query = request.GET.get('q', '')
    location = request.GET.get('location', '')
    employment_type = request.GET.get('employment_type', '')
    experience_level = request.GET.get('experience_level', '')
    sort = request.GET.get('sort', '-posted_at')

    jobs = JobPosting.objects.filter(is_active=True)
    if query:
        jobs = jobs.filter(
            Q(title__icontains=query) |
            Q(company__icontains=query) |
            Q(location__icontains=query)
        )
    if location:
        jobs = jobs.filter(location__iexact=location)
    if employment_type:
        jobs = jobs.filter(employment_type=employment_type)
    if experience_level:
        jobs = jobs.filter(experience_level=experience_level)

    # Validate sort field to avoid injection
    allowed_sorts = {
        '-posted_at': '-posted_at',
        'posted_at': 'posted_at',
        'title': 'title',
    }
    order_field = allowed_sorts.get(sort, '-posted_at')
    jobs = jobs.order_by(order_field)

    return render(request, "jobs/job_board_list.html", {
        "jobs": jobs,
        "query": query,
        "selected_location": location,
        "selected_employment_type": employment_type,
        "selected_experience_level": experience_level,
        "selected_sort": sort,
    })


def job_board_detail(request, pk):
    job = get_object_or_404(JobPosting, pk=pk, is_active=True)
    has_applied = False
    is_owner = False
    if request.user.is_authenticated:
        if hasattr(request.user, 'profile') and request.user.profile.role == "SEEKER":
            has_applied = Application.objects.filter(job=job, applicant=request.user).exists()
        if hasattr(request.user, 'profile') and request.user.profile.role == "EMPLOYER":
            is_owner = (job.employer == request.user)
    return render(request, "jobs/job_board_detail.html", {
        "job": job,
        "has_applied": has_applied,
        "is_owner": is_owner,
    })


@login_required
def apply_job(request, pk):
    job = get_object_or_404(JobPosting, pk=pk, is_active=True)

    # Only job seekers can apply
    if not hasattr(request.user, 'profile') or request.user.profile.role != "SEEKER":
        messages.error(request, "Only job seekers can apply.")
        return redirect("job_board_detail", pk=pk)

    # Prevent duplicate
    if Application.objects.filter(job=job, applicant=request.user).exists():
        messages.info(request, "You have already applied to this job.")
        return redirect("my_applications")

    if request.method == "POST":
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.applicant = request.user
            application.save()
            messages.success(request, "Application submitted successfully.")
            return redirect("my_applications")
    else:
        form = ApplicationForm()

    return render(request, "jobs/job_apply.html", {"form": form, "job": job})


@login_required
def my_applications(request):
    query = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')

    applications = Application.objects.filter(applicant=request.user).select_related('job').order_by('-applied_at')

    if query:
        applications = applications.filter(
            Q(job__title__icontains=query) |
            Q(job__company__icontains=query) |
            Q(job__location__icontains=query)
        )
    if status_filter:
        applications = applications.filter(status=status_filter)

    return render(request, "jobs/my_applications.html", {
        "applications": applications,
        "query": query,
        "status_filter": status_filter,
        "status_choices": Application.STATUS_CHOICES,
    })


def is_employer(user):
    return user.is_authenticated and hasattr(user, 'profile') and user.profile.role == "EMPLOYER"


def is_seeker(user):
    return user.is_authenticated and hasattr(user, 'profile') and user.profile.role == "SEEKER"


employer_required = user_passes_test(is_employer, login_url='job_board_list')
seeker_required = user_passes_test(is_seeker, login_url='job_board_list')


@employer_required
def post_job(request):
    if request.method == "POST":
        form = JobPostingForm(request.POST)
        if form.is_valid():
            job_post = form.save(commit=False)
            job_post.employer = request.user
            job_post.save()
            messages.success(request, "Job posted successfully.")
            return redirect("my_jobs")
    else:
        form = JobPostingForm()
    return render(request, "jobs/job_post_form.html", {"form": form})


@employer_required
def my_jobs(request):
    jobs = JobPosting.objects.filter(employer=request.user).order_by('-posted_at')
    return render(request, "jobs/my_jobs.html", {"jobs": jobs})


@employer_required
def edit_job(request, pk):
    job = get_object_or_404(JobPosting, pk=pk, employer=request.user)
    if request.method == "POST":
        form = JobPostingForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, "Job updated.")
            return redirect("my_jobs")
    else:
        form = JobPostingForm(instance=job)
    return render(request, "jobs/job_post_form.html", {"form": form, "job": job})


@employer_required
def delete_job(request, pk):
    job = get_object_or_404(JobPosting, pk=pk, employer=request.user)
    if request.method == "POST":
        job.delete()
        messages.success(request, "Job deleted.")
        return redirect("my_jobs")
    return render(request, "jobs/job_post_confirm_delete.html", {"job": job})


@employer_required
def toggle_job(request, pk):
    job = get_object_or_404(JobPosting, pk=pk, employer=request.user)
    job.is_active = not job.is_active
    job.save()
    messages.success(request, f"Job {'activated' if job.is_active else 'deactivated'}.")
    return redirect("my_jobs")


@employer_required
def job_applicants(request, pk):
    job = get_object_or_404(JobPosting, pk=pk, employer=request.user)
    applications = Application.objects.filter(job=job).select_related('applicant', 'applicant__profile').order_by('-applied_at')
    if request.method == "POST":
        # handle status update for a specific application
        app_id = request.POST.get('application_id')
        new_status = request.POST.get('status')
        if app_id and new_status:
            app = get_object_or_404(Application, pk=app_id, job=job)
            if new_status in dict(Application.STATUS_CHOICES):
                app.status = new_status
                app.save()
                messages.success(request, f"Status updated for {app.applicant.username}.")
            else:
                messages.error(request, "Invalid status.")
        return redirect("job_applicants", pk=pk)
    return render(request, "jobs/job_applicants.html", {
        "job": job,
        "applications": applications,
        "status_choices": Application.STATUS_CHOICES,
    })


@seeker_required
def dashboard(request):
    applications = Application.objects.filter(applicant=request.user).select_related('job')
    total = applications.count()
    status_data = []
    for value, label in Application.STATUS_CHOICES:
        count = applications.filter(status=value).count()
        status_data.append({"label": label, "value": value, "count": count})
    recent = applications.order_by('-applied_at')[:5]
    return render(request, "jobs/dashboard.html", {
        "total": total,
        "status_data": status_data,
        "recent": recent,
    })


@login_required
def profile(request):
    user = request.user
    profile = user.profile
    if request.method == "POST":
        if "cancel" in request.POST:
            return redirect("profile")
        user_form = UserForm(request.POST, instance=user)
        if profile.role == "SEEKER":
            profile_form = SeekerProfileForm(request.POST, request.FILES, instance=profile)
        else:
            profile_form = EmployerProfileForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("profile")
    else:
        user_form = UserForm(instance=user)
        if profile.role == "SEEKER":
            profile_form = SeekerProfileForm(instance=profile)
        else:
            profile_form = EmployerProfileForm(instance=profile)

    # Calculate profile completeness
    profile_completeness = 0
    has_photo = False
    has_resume = False
    if profile.role == "SEEKER":
        fields = [
            user.first_name,
            user.last_name,
            user.email,
            profile.phone,
            profile.location,
            profile.skills,
            profile.bio,
            profile.contact_email,
            profile.profile_photo,
            profile.resume,
        ]
        filled = sum(1 for f in fields if f)
        profile_completeness = int((filled / len(fields)) * 100)
    else:
        fields = [
            user.first_name,
            user.last_name,
            user.email,
            profile.phone,
            profile.location,
            profile.contact_email,
            profile.company_name,
            profile.company_website,
            profile.company_location,
            profile.company_description,
            profile.contact_phone,
        ]
        filled = sum(1 for f in fields if f)
        profile_completeness = int((filled / len(fields)) * 100)

    # Check actual file existence
    if profile.profile_photo:
        has_photo = profile.profile_photo.storage.exists(profile.profile_photo.name)
    if profile.resume:
        has_resume = profile.resume.storage.exists(profile.resume.name)

    return render(request, "jobs/profile.html", {
        "profile": profile,
        "user": user,
        "user_form": user_form,
        "profile_form": profile_form,
        "profile_completeness": profile_completeness,
        "has_photo": has_photo,
        "has_resume": has_resume,
    })


@employer_required
def employer_dashboard(request):
    jobs_qs = JobPosting.objects.filter(employer=request.user)
    total_jobs = jobs_qs.count()
    active_jobs = jobs_qs.filter(is_active=True).count()
    inactive_jobs = jobs_qs.filter(is_active=False).count()
    total_applicants = Application.objects.filter(job__employer=request.user).count()

    jobs_with_stats = jobs_qs.annotate(
        applicant_count=Count('applications'),
        pending_count=Count('applications', filter=Q(applications__status='Pending')),
        interview_count=Count('applications', filter=Q(applications__status='Interview')),
        accepted_count=Count('applications', filter=Q(applications__status='Accepted')),
        rejected_count=Count('applications', filter=Q(applications__status='Rejected')),
    ).order_by('-posted_at')

    return render(request, "jobs/employer_dashboard.html", {
        "total_jobs": total_jobs,
        "active_jobs": active_jobs,
        "inactive_jobs": inactive_jobs,
        "total_applicants": total_applicants,
        "jobs": jobs_with_stats,
    })