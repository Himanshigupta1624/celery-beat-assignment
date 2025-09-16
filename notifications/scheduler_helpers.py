import json
import uuid
import datetime
import pytz
from django.utils import timezone
from django_celery_beat.models import (CrontabSchedule, PeriodicTask, IntervalSchedule, ClockedSchedule)


# Helper to create predefined periodic tasks


def ensure_daily_9am():
    tz = timezone.get_current_timezone_name()
    schedule, _ = CrontabSchedule.objects.get_or_create(minute="0", hour="9", day_of_week="*", day_of_month="*", month_of_year="*", timezone=tz)
    PeriodicTask.objects.update_or_create(
    name="daily-report-9am",
    defaults={"task": "notifications.tasks.daily_report_task", "crontab": schedule, "enabled": True},
    )


def ensure_weekly_monday_2am():
    tz = timezone.get_current_timezone_name()
    schedule, _ = CrontabSchedule.objects.get_or_create(minute="0", hour="2", day_of_week="1", timezone=tz)
    PeriodicTask.objects.update_or_create(
    name="weekly-cleanup-monday-2am",
    defaults={"task":"notifications.tasks.weekly_cleanup_task", "crontab": schedule, "enabled": True},
    )


def ensure_hourly_status():
    interval, _ = IntervalSchedule.objects.get_or_create(every=1, period=IntervalSchedule.HOURS)
    PeriodicTask.objects.update_or_create(
    name="hourly-status-check",
    defaults={"task":"notifications.tasks.hourly_status_check_task", "interval": interval, "enabled": True},
    )


# Dynamic scheduler


def create_crontab_task(task_name, crontab_kwargs, task_path, args=None, kwargs=None, enabled=True, description=None):
    """
    Create a periodic task with a crontab schedule.
    crontab_kwargs: dict with minute, hour, day_of_week, day_of_month, month_of_year, timezone
    task_path: e.g. 'notifications.tasks.daily_report_task'
    args: list, kwargs: dict
    """
    schedule, _ = CrontabSchedule.objects.get_or_create(**crontab_kwargs)
    unique_name = f"{task_name}-{uuid.uuid4().hex[:8]}"
    pt = PeriodicTask.objects.create(
        name=unique_name,
        task=task_path,
        crontab=schedule,
        args=json.dumps(args or []),
        kwargs=json.dumps(kwargs or {}),
        enabled=enabled,
        description=description or "",
    )
    return pt


def create_interval_task(task_name, every, period, task_path, args=None, kwargs=None, enabled=True, description=None):
    interval, _ = IntervalSchedule.objects.get_or_create(every=every, period=period)
    unique_name = f"{task_name}-{uuid.uuid4().hex[:8]}"
    pt = PeriodicTask.objects.create(
        name=unique_name,
        task=task_path,
        interval=interval,
        args=json.dumps(args or []),
        kwargs=json.dumps(kwargs or {}),
        enabled=enabled,
        description=description or "",
    )
    return pt


def create_clocked_task(task_name, clocked_time, task_path, args=None, kwargs=None, enabled=True, description=None):
    """
    Create a one-time scheduled task.
    clocked_time: aware datetime
    """
    clocked, _ = ClockedSchedule.objects.get_or_create(clocked_time=clocked_time)
    unique_name = f"{task_name}-{uuid.uuid4().hex[:8]}"
    pt = PeriodicTask.objects.create(
        name=unique_name,
        task=task_path,
        clocked=clocked,
        one_off=True,
        args=json.dumps(args or []),
        kwargs=json.dumps(kwargs or {}),
        enabled=enabled,
        description=description or "",
    )
    return pt


def modify_task(task_id, **updates):
    """
    Modify an existing scheduled task by id.
    """
    try:
        pt = PeriodicTask.objects.get(id=task_id)
        for k, v in updates.items():
            setattr(pt, k, v)
        pt.save()
        return pt
    except PeriodicTask.DoesNotExist:
        return None


def delete_task(task_id):
    """
    Delete a scheduled task by id.
    """
    try:
        pt = PeriodicTask.objects.get(id=task_id)
        pt.delete()
        return True
    except PeriodicTask.DoesNotExist:
        return False


def list_scheduled_tasks():
    """
    List all scheduled tasks.
    """
    return PeriodicTask.objects.all()


def get_task_history(task_id):
    """
    Return execution history for a task (if using django-celery-results).
    """
    from django_celery_results.models import TaskResult
    pt = PeriodicTask.objects.filter(id=task_id).first()
    if not pt:
        return []
    return TaskResult.objects.filter(task_name=pt.task).order_by('-date_done')