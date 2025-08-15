from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Article, Event
from .utils import send_notification_email
from django.contrib.auth.models import User

@receiver(post_save, sender=Article)
def notify_admins_article_submission(sender, instance, created, **kwargs):
    if created:
        admins = User.objects.filter(userprofile__role='admin').values_list('email', flat=True)
        subject = f"مقاله جدید: {instance.title}"
        message = f"کاربر {instance.submitted_by.username} مقاله‌ای با عنوان '{instance.title}' ارسال کرده است."
        send_notification_email(subject, message, list(admins))


@receiver(post_save, sender=Event)
def notify_members_on_new_event(sender, instance, created, **kwargs):
    if created:
        users_emails = User.objects.values_list('email', flat=True)
        subject = f"رویداد جدید: {instance.title}"
        message = (
            f"رویداد جدیدی با عنوان '{instance.title}' ثبت شده است.\n\n"
            f"توضیحات:\n{instance.description}\n\n"
            f"تاریخ برگزاری: {instance.date.strftime('%Y-%m-%d %H:%M')}"
        )
        send_notification_email(subject, message, list(users_emails))
        print("Email sending function called.")



