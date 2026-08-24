from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.files.uploadedfile import UploadedFile
from .models import Job, JobPosting, Application, Profile


class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-input"}),
            "last_name": forms.TextInput(attrs={"class": "form-input"}),
            "email": forms.EmailInput(attrs={"class": "form-input"}),
        }


class SeekerProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            "phone",
            "location",
            "contact_email",
            "profile_photo",
            "resume",
            "skills",
            "bio",
        ]
        widgets = {
            "phone": forms.TextInput(attrs={"class": "form-input"}),
            "location": forms.TextInput(attrs={"class": "form-input"}),
            "contact_email": forms.EmailInput(attrs={"class": "form-input"}),
            "profile_photo": forms.FileInput(attrs={"class": "form-input", "accept": "image/jpeg,image/png,image/webp", "style": "display:block; position:absolute; left:-9999px; opacity:0; width:0.1px; height:0.1px;"}),
            "resume": forms.FileInput(attrs={"class": "form-input", "accept": "application/pdf", "style": "display:block; position:absolute; left:-9999px; opacity:0; width:0.1px; height:0.1px;"}),
            "skills": forms.Textarea(attrs={"class": "form-input", "rows": 3, "placeholder": "Python, Django, React, SQL"}),
            "bio": forms.Textarea(attrs={"class": "form-input", "rows": 4, "placeholder": "Tell us about yourself..."}),
        }

    def clean_profile_photo(self):
        photo = self.cleaned_data.get("profile_photo")
        if photo and isinstance(photo, UploadedFile):
            valid_types = ["image/jpeg", "image/png", "image/webp"]
            if photo.content_type not in valid_types:
                raise forms.ValidationError("Only JPG, PNG, or WEBP images are allowed.")
            if photo.size > 5 * 1024 * 1024:
                raise forms.ValidationError("Image file size must be under 5 MB.")
        return photo

    def clean_resume(self):
        resume = self.cleaned_data.get("resume")
        if resume and isinstance(resume, UploadedFile):
            if resume.content_type != "application/pdf":
                raise forms.ValidationError("Only PDF files are allowed.")
            if resume.size > 10 * 1024 * 1024:
                raise forms.ValidationError("Resume file size must be under 10 MB.")
        return resume


class EmployerProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            "phone",
            "location",
            "contact_email",
            "profile_photo",
            "company_name",
            "company_location",
            "company_website",
            "company_description",
            "contact_phone",
        ]
        widgets = {
            "phone": forms.TextInput(attrs={"class": "form-input"}),
            "location": forms.TextInput(attrs={"class": "form-input"}),
            "contact_email": forms.EmailInput(attrs={"class": "form-input"}),
            "profile_photo": forms.FileInput(attrs={"class": "form-input", "accept": ".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp", "style": "display:block; position:absolute; left:-9999px;"}),
            "company_name": forms.TextInput(attrs={"class": "form-input"}),
            "company_location": forms.TextInput(attrs={"class": "form-input"}),
            "company_website": forms.URLInput(attrs={"class": "form-input"}),
            "company_description": forms.Textarea(attrs={"class": "form-input", "rows": 4, "placeholder": "Describe your company..."}),
            "contact_phone": forms.TextInput(attrs={"class": "form-input"}),
        }

    def clean_profile_photo(self):
        photo = self.cleaned_data.get("profile_photo")
        if photo and isinstance(photo, UploadedFile):
            valid_types = ["image/jpeg", "image/png", "image/webp"]
            if photo.content_type not in valid_types:
                raise forms.ValidationError("Only JPG, PNG, or WEBP images are allowed.")
            if photo.size > 5 * 1024 * 1024:
                raise forms.ValidationError("Image file size must be under 5 MB.")
        return photo


class RegisterForm(UserCreationForm):
    ROLE_CHOICES = [
        ("SEEKER", "Job Seeker"),
        ("EMPLOYER", "Employer"),
    ]
    role = forms.ChoiceField(choices=ROLE_CHOICES, widget=forms.RadioSelect, label="Account Type")
    email = forms.EmailField(required=True, label="Email")
    # Seeker fields
    phone = forms.CharField(max_length=20, required=False, label="Phone Number")
    contact_email = forms.EmailField(required=False, label="Contact Email")
    location = forms.CharField(max_length=150, required=False, label="Location")
    # Employer fields
    company_name = forms.CharField(max_length=150, required=False, label="Company Name")
    employer_contact_email = forms.EmailField(required=False, label="Company Contact Email")
    employer_contact_phone = forms.CharField(max_length=20, required=False, label="Company Contact Phone")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "password1", "password2", "role")


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ["resume", "cover_letter"]
        widgets = {
            "resume": forms.ClearableFileInput(attrs={"accept": "application/pdf"}),
            "cover_letter": forms.Textarea(attrs={"rows": 5, "placeholder": "Optional cover letter"}),
        }

    def clean_resume(self):
        resume = self.cleaned_data.get("resume")
        if not resume:
            raise forms.ValidationError("Resume is required.")
        # Check content type
        if isinstance(resume, UploadedFile):
            if resume.content_type != "application/pdf":
                raise forms.ValidationError("Only PDF files are allowed.")
            # Check file size (5 MB)
            if resume.size > 5 * 1024 * 1024:
                raise forms.ValidationError("File size must be under 5 MB.")
        return resume


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            "company",
            "job_title",
            "location",
            "salary",
            "status",
            "applied_date",
            "job_url",
            "notes",
        ]
        widgets = {
            "company": forms.TextInput(attrs={}),
            "job_title": forms.TextInput(attrs={}),
            "location": forms.TextInput(attrs={}),
            "salary": forms.TextInput(attrs={}),
            "status": forms.Select(),
            "applied_date": forms.DateInput(attrs={"type": "date"}),
            "job_url": forms.URLInput(attrs={}),
            "notes": forms.Textarea(attrs={"rows": 4}),
        }


class JobPostingForm(forms.ModelForm):
    class Meta:
        model = JobPosting
        fields = [
            "title",
            "company",
            "department",
            "location",
            "work_mode",
            "employment_type",
            "experience_level",
            "salary",
            "description",
            "requirements",
            "skills",
            "expires_at",
        ]
        widgets = {
            "title": forms.TextInput(attrs={}),
            "company": forms.TextInput(attrs={}),
            "department": forms.TextInput(attrs={}),
            "location": forms.TextInput(attrs={}),
            "work_mode": forms.Select(),
            "employment_type": forms.Select(),
            "experience_level": forms.Select(),
            "salary": forms.TextInput(attrs={}),
            "description": forms.Textarea(attrs={"rows": 5}),
            "requirements": forms.Textarea(attrs={"rows": 4}),
            "skills": forms.TextInput(attrs={}),
            "expires_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }
