from django.urls import path
from .views import ScheduleTaskView, ScheduledTasksListView, CancelTaskView, TaskHistoryView

urlpatterns = [
	path("schedule-task/", ScheduleTaskView.as_view(), name="schedule-task"),
	path("scheduled-tasks/", ScheduledTasksListView.as_view(), name="scheduled-tasks"),
	path("cancel-task/<int:task_id>/", CancelTaskView.as_view(), name="cancel-task"),
	path("task-history/<int:task_id>/", TaskHistoryView.as_view(), name="task-history"),
]
