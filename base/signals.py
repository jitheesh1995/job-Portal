from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Application


@receiver(post_save, sender=Application)
def notify_employer_new_application(sender, instance, created, **kwargs):
    if created:
        print("SIGNAL TRIGGERED!")
        job = instance.job
        employer_user = job.company.owner
        candidate_user = instance.candidate.user

        subject = f"New Application for {job.title}"

        message = (
            f"Dear {employer_user.username},\n\n"
            f"A new candidate has applied for your job:\n"
            f"Job: {job.title}\n"
            f"Candidate: {candidate_user.username} ({candidate_user.email})\n\n"
            f"Log in to your employer dashboard to review the full details.\n\n"
            f"Thank You,\n"
            f"Job Portal Team"
        )

        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [employer_user.email],
            fail_silently=False,
        )
