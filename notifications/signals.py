from django.db.models.signals import post_save
from django.dispatch import receiver
from users.models import User
from .scheduler_helpers import schedule_birthday_email_for


@receiver(post_save, sender=User)
def handle_user_save(sender, instance, created, **kwargs):
    if created and instance.birthday:
    # optionally schedule the birthday email
      schedule_birthday_email_for(instance)