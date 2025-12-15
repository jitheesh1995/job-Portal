from django.contrib import admin
from django.contrib.auth.admin import UserAdmin # Registering User without UserAdmin breaks many admin functions.
from .models import User, Company, Job, CandidateProfile, Application, SavedJob

# Register your models here.

admin.site.register(User, UserAdmin) #registering custom user model.

admin.site.register(Company)
admin.site.register(Job)
admin.site.register(CandidateProfile)
admin.site.register(Application)
admin.site.register(SavedJob)
