from django.shortcuts import render, redirect, get_object_or_404
from .models import Job, CandidateProfile,Company, Application, SavedJob
from .forms import LoginForm, SignupForm, CandidateForm, JobForm, CompanyForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404, HttpResponseForbidden
from django.contrib import messages
from django.db.models import Count # To be used with the annotate() that adds a single field to all DB rows.,like count()
from django.core.paginator import Paginator
from django.utils import timezone
from datetime import timedelta


# Create your views here.
def home(request):
    query = request.GET.get("q", "").strip() # for getting the user searched query and uses i_contains to fetch results and pass to jobs variable and to template.
    location = request.GET.get("location", "")
    category = request.GET.get("category", "") 

    job_categories = Job.objects.values_list('category', flat=True).distinct()
    all_locations = Job.objects.values_list('location', flat=True).distinct()
    
    jobs = Job.objects.filter(status="open").order_by('-created')
    if query:
        jobs = jobs.filter(title__icontains=query)
    if location:
        jobs = jobs.filter(location__iexact=location)
    if category:
        jobs = jobs.filter(category__iexact=category)

    # implementing pagination. A pagination is used to prevent loading all the data being dumped into template and also thus improves loading time.
    paginator = Paginator(jobs, 12)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {'jobs': page_obj, 
               'job_categories': job_categories,
               "all_locations": all_locations,
               'query': query, 
               "location": location,
               "category": category,
               "page_obj": page_obj,      
            }
    return render(request, 'base/home.html', context)


def user_login(request):
    if request.method == "POST":
        form = LoginForm(request.POST)

        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]
            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)

                if user.role == "employer":
                    return redirect("employer_dashboard")
                else:
                    return redirect("candidate_dashboard")

            else:
                form.add_error(None, "Invalid username or password")

    else:
        form = LoginForm()

    context = {"form": form}
    return render(request, "base/login.html", context)


def user_logout(request):
    logout(request) # flushes the session that removes the user instance,so only 'request' obj as argument is needed and not the 'user' obj as in the login().
    return redirect("home")


def user_signup(request):
    if request.method == "POST":
        form = SignupForm(request.POST)

        if form.is_valid():
            user = form.save() # form.save() only returns a user object.
            login(request, user)  # logged user in after signup,also user obj is made available to all templates by django.
            
            if user.role == "employer":
                Company.objects.create(
                    owner=user,
                    name=f"{user.username}'s Company"
                )
                return redirect("employer_dashboard")
            
            CandidateProfile.objects.create(user = user)
            return redirect("candidate_dashboard")
    else:
        form = SignupForm()

    context = {"form": form}
    return render(request, "base/signup.html", context)


@login_required
def employer_home(request):
    if request.user.role != "employer":
        return redirect("home")
    
    jobs = (
        Job.objects.filter(company=request.user.company)
        .annotate(applicant_count=Count("application"))
        .order_by("-created")
    )
    active_jobs = jobs.filter(status="open").count()
    total_Applicants = Application.objects.filter(job__company = request.user.company).count()
    one_week_ago = timezone.now() - timedelta(days=7)
    new_applicants = Application.objects.filter(
        job__company=request.user.company,
        applied_at__gte=one_week_ago # The __gte is django lookup operator like i__contains.
    ).count()
    
    # jobs = Job.objects.filter(company=request.user.company).order_by("-created")
    recent_applications = (Application.objects.filter(job__company=request.user.company).select_related("job", "candidate__user").order_by("-applied_at")[:10])
    
    context = {"jobs": jobs,
               "active_jobs": active_jobs,
               "recent_applications": recent_applications, 
               "total_Applicants": total_Applicants,
               "new_applicants": new_applicants
               }   
    return render(request, "base/employer_dashboard.html", context)


@login_required
def candidate_home(request):
    if request.user.role != "candidate":
        return redirect("home")
    
    candidate =  CandidateProfile.objects.get(user = request.user)
    recently_applied = (Application.objects.filter(candidate=candidate).select_related("job", "job__company").order_by('-applied_at')[:5])
    saved_jobs = (SavedJob.objects.filter(candidate=candidate).select_related("job", "job__company").order_by('-saved_at')[:5])

    context = {'candidate': candidate,
               "recently_applied": recently_applied,
               "saved_jobs": saved_jobs
            }
    return render(request, "base/candidate_dashboard.html", context)


@login_required
def edit_profile(request):
    candidate = CandidateProfile.objects.get(user = request.user)
    if request.method == 'POST':
        form = CandidateForm(request.POST, request.FILES, instance = candidate) # use instance to save data in the existing form rather than creating a new one.
        
        if form.is_valid():
            form.save()

        return redirect('candidate_dashboard')
    else:
        form = CandidateForm(instance=candidate)

    context = {'form': form}
    return render(request, "base/edit-profile.html", context)


@login_required
def create_job(request):
    if request.method == "POST":
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.company = request.user.company 
            job.save()
            return redirect("employer_dashboard")        
    else:
        form = JobForm()

    return render(request, "base/create_job.html", {"form": form})


@login_required
def update_job(request, job_id):
    job = get_object_or_404(Job, id=job_id, company=request.user.company)

    if request.method == "POST":
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            return redirect("employer_dashboard")
    else:
        form = JobForm(instance=job)

    return render(request, "base/update_job.html", {"form": form})


@login_required
def delete_job(request, job_id):
    job = get_object_or_404(Job, id=job_id, company=request.user.company)

    if request.method == "POST":
        job.delete()
        return redirect("employer_dashboard")

    return render(request, "base/delete_job.html", {"job": job})


def job_details(request, job_id):
    application_exists = False
    job = get_object_or_404(Job, id=job_id)
    saved_job_exists = False

    if request.user.is_authenticated and request.user.role == "candidate":
        profile = request.user.candidateprofile
        application_exists = Application.objects.filter(candidate=profile, job=job).exists()
        saved_job_exists = SavedJob.objects.filter(candidate=profile, job=job).exists()

    context = {
        'job': job,
        'application_exists': application_exists,
        "saved_job_exists": saved_job_exists
    }

    return render(request, "base/job_details.html", context)


@login_required
def edit_company(request): 
    company = request.user.company

    if request.method == "POST":
        form = CompanyForm(request.POST, request.FILES, instance=company)
        if form.is_valid():
            form.save()
            return redirect("employer_dashboard")
    else:
        form = CompanyForm(instance=company)

    return render(request, "base/edit_company.html", {"form": form})


@login_required
def candidate_download_resume(request):
    candidate = request.user.candidateprofile

    if not candidate.resume:
        raise Http404("Resume not uploaded")

    return FileResponse(
        candidate.resume.open("rb"),
        as_attachment=True,
        filename=candidate.resume.name.split('/')[-1]
    )


@login_required
def apply_job(request, job_id):
    if request.user.role != "candidate":
        messages.error(request, "Only candidates can apply.")
        return redirect('job_details', job_id=job_id)

    candidate_profile = get_object_or_404(CandidateProfile, user=request.user)
    job = get_object_or_404(Job, id=job_id)

    if job.status != "open":
        return HttpResponseForbidden("This job is closed.")

    # Check duplicate application
    if Application.objects.filter(candidate=candidate_profile, job=job).exists():
        messages.warning(request, "You have already applied for this job.")
        return redirect('job_details', job_id=job_id)

    # Create new application
    Application.objects.create(candidate=candidate_profile, job=job)
    messages.success(request, "Application submitted successfully!")

    return redirect('job_details', job_id=job_id)


@login_required
def toggle_save_job(request, job_id):
    if request.user.role != "candidate":
        messages.error(request, "Only candidates can save jobs.")
        return redirect('job_details', job_id=job_id)

    candidate_profile = get_object_or_404(CandidateProfile, user=request.user)
    job = get_object_or_404(Job, id=job_id)

    saved = SavedJob.objects.filter(candidate=candidate_profile, job=job)

    if saved.exists():
        saved.delete()
        messages.info(request, "Job removed from saved list.")
    else:
        SavedJob.objects.create(candidate=candidate_profile, job=job)
        messages.success(request, "Job saved successfully!")

    return redirect('job_details', job_id=job_id)


@login_required
def review_application(request, job_id):
    current_job_applications = (
        Application.objects.filter(job_id=job_id, job__company=request.user.company)
        .select_related("job", "candidate__user")
        .order_by("-applied_at")
        )
    
    context = {"current_job_applications": current_job_applications}    
    return render(request, "base/review_application.html", context)


@login_required
def toggle_job_status(request, job_id):
    job = get_object_or_404(Job, id=job_id, company=request.user.company)

    job.status = "closed" if job.status == "open" else "open"
    job.save()

    return redirect("employer_dashboard")





