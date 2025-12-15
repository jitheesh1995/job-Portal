from django.db import models
# from django.contrib.auth.models import User # this User class is overridden by the custom User class inherited from the AbstractUserClass
# using custom User model, using AbstractUser class,so no need to remove.
from django.contrib.auth.models import AbstractUser
#for referring the custom User model created,its the django recommended way.
from django.conf import settings


# Create your models here.
# Users: use Django User + extend with profile models

#making custom User model, using AbstractUser class,do need to delete db data and make initial migrations
class User(AbstractUser):
    ROLE_CHOICES = [
        ("candidate", "Candidate"),
        ("employer", "Employer"),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES)


class Company(models.Model):
    owner = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    website = models.URLField(blank=True)
    logo = models.ImageField(upload_to="company_logos/", null=True, blank=True)
    
    def __str__(self):
        return self.name


class Job(models.Model):
    STATUS_CHOICES = [
        ("open", "Open"),
        ("closed", "Closed"),
    ]

    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=100)
    location = models.CharField(max_length=150)
    description = models.TextField()    
    created = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="open")


    def __str__(self):
        return f"{self.title} ({self.company.name})"
    
    # This is for overriding the save() and convert the user entries to the database as we wanted.
    def save(self, *args, **kwargs):
        if self.category:
            self.category = self.category.strip().title()
        if self.location:
            self.location = self.location.strip().title()
        super().save(*args, **kwargs)


class CandidateProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    education = models.CharField(max_length=255, blank=True)
    location = models.CharField(max_length=255, blank=True)
    skills = models.TextField(blank=True)
    experience = models.CharField(max_length=50, blank=True, null=True)
    resume = models.FileField(upload_to="resumes/", null=True, blank=True)
    profile_picture = models.ImageField(upload_to="profile_pictures/", null=True, blank=True)
    

    def __str__(self):
        return self.user.username
    
    # This is for making the database entries title() characters for better UI.This save() override ensures data standardization before it is stored in the database.
    def save(self, *args, **kwargs):
        if self.full_name:
            self.full_name = self.full_name.strip().title()
        if self.location:
            self.location = self.location.strip().title()
        super().save(*args, **kwargs)


class Application(models.Model):
    candidate = models.ForeignKey(CandidateProfile, on_delete=models.CASCADE)
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:                                 # meta class is like settings for a class and not changing the class data, instead changing how they output.
        unique_together = ("candidate", "job")  # this enforces the dtaabase to prevent duplicte entries(john a applied twise for job a,like that)
        indexes = [
            models.Index(fields=["candidate"]), # indexing uses the b-tree alogorithm to create indexes for the 2 fields during migrate. that boosts the database level speed during database query..
            models.Index(fields=["job"]),
        ]

    def __str__(self):
        return f"{self.candidate.user.username} → {self.job.title}"
        

class SavedJob(models.Model):
    candidate = models.ForeignKey(CandidateProfile, on_delete=models.CASCADE)
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("candidate", "job")
        indexes = [
            models.Index(fields=["candidate"]),
            models.Index(fields=["job"]),
        ]

    def __str__(self):
        return f"{self.candidate.user.username} saved {self.job.title}"
