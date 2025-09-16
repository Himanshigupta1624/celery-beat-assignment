import json
from celery import shared_task
from celery.utils.log import get_task_logger
from django.utils import timezone
from django.core.mail import send_mail


logger = get_task_logger(__name__)


@shared_task(bind=True, max_retries=6)
def daily_report_task(self):
    logger.info("Running daily_report_task at %s", timezone.now())
    # your report logic here
    return {"status":"ok"}


@shared_task(bind=True, max_retries=6)
def weekly_cleanup_task(self):
    logger.info("Running weekly_cleanup_task at %s", timezone.now())
    # cleanup logic here
    return {"cleaned": True}


@shared_task(bind=True, max_retries=6)
def hourly_status_check_task(self):
    logger.info("Running hourly_status_check_task at %s", timezone.now())
    # status check logic
    return {"status":"ok"}


@shared_task(bind=True, max_retries=6)
def email_scheduler_task(self, email_data_json):
    """
    email_data_json: JSON string or dict with keys: subject, body, to (list), from_email (optional)
    """
    try:
        if isinstance(email_data_json, str):
            email_data = json.loads(email_data_json)
        else:
            email_data = email_data_json

        send_mail(
            subject=email_data.get("subject", ""),
            message=email_data.get("body", ""),
            from_email=email_data.get("from_email", None),
            recipient_list=email_data.get("to", []),
            fail_silently=False,
        )
        logger.info("Sent email to %s", email_data.get("to"))
        return {"sent": True}
    except Exception as exc:
        logger.exception("Failed to send scheduled email: %s", exc)
        raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))