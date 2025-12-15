from django.urls import path, reverse_lazy
from . import views
from django.contrib.auth import views as auth_views # for password reset django builtin

# patterns shown in order in which i created this project.
urlpatterns = [

    path('', views.home, name='home'),
    path('job_details/<int:job_id>', views.job_details, name='job_details'),

    #used django admin to add the first users inorder to do the login and logout functionality.
    path('login', views.user_login, name='login'),
    path("logout/", views.user_logout, name="logout"),
    path("signup/", views.user_signup, name="signup"),

    #created a custom User model and created the below 2 roles for someone posting the signup form.
    path('employer_dashboard', views.employer_home, name='employer_dashboard'),
    path('candidate_dashboard', views.candidate_home, name='candidate_dashboard'),
    path('edit-profile', views.edit_profile, name='edit-profile'),

    path("create_job/", views.create_job, name="create_job"),
    path("update_job/<int:job_id>", views.update_job, name="update_job"),
    path("delete_job/<int:job_id>", views.delete_job, name="delete_job"),

    path("edit_company/", views.edit_company, name="edit_company"),
    path("download-resume/", views.candidate_download_resume, name="candidate-download-resume"),
    path('apply_job/<int:job_id>', views.apply_job, name='apply_job'),  
    path("save//<int:job_id>", views.toggle_save_job, name="toggle_save_job"),

    path("review_application/<int:job_id>", views.review_application, name="review_application"),
    path("toggle-status/<int:job_id>", views.toggle_job_status, name="toggle_job_status"),


    #password reset class based view used.
    path('password-reset/', auth_views.PasswordResetView.as_view(
    template_name='base/password_reset.html',
    email_template_name='base/password_reset_email.html',
    html_email_template_name='base/password_reset_email.html',
    subject_template_name='base/password_reset_subject.txt',
    success_url=reverse_lazy('password_reset_done')
    ), name='password_reset'),

    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='base/password_reset_done.html'
    ), name='password_reset_done'),

    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='base/password_reset_confirm.html',
        success_url='/password-reset-complete/'
    ), name='password_reset_confirm'),

    path('password-reset-complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='base/password_reset_complete.html'
    ), name='password_reset_complete'),
        
]


