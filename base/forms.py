from django import forms
from .models import User, CandidateProfile, Job, Company
# from django.contrib.auth.hashers import make_password #because if the modelform is used for forms,which is old practise, then we needs manual hashing password and storing, istead --
# we use the User creation form that handles everything like password hashing,validation,custom field etc.
from django.contrib.auth.forms import UserCreationForm


class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)


class SignupForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):   #only the .Meta used when we inherit from a class that also have a meta class. in this case UserCreationForm class.
        model = User
        fields = ["username", "email", "password1", "password2", "role"]
        help_texts = {
            "username": None,
            "password1": "",
            "password2": "",
        }


class CandidateForm(forms.ModelForm):
    class Meta:
        model = CandidateProfile
        fields = [
            "full_name",
            "phone",
            "education",
            "location",
            "skills",
            "experience",
            "resume",
            "profile_picture",
        ]


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            "title",
            "category",
            "location",
            "description",
            "status",
        ]

        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "category": forms.TextInput(attrs={"class": "form-control"}),
            "location": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "status": forms.Select(attrs={"class": "form-control"}),
        }


class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ["name", "description", "website", "logo"]
