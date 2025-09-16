
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from . import scheduler_helpers
from .serializers import ScheduleTaskSerializer, CancelTaskSerializer

class ScheduleTaskView(APIView):
	def post(self, request):
		serializer = ScheduleTaskSerializer(data=request.data)
		if serializer.is_valid():
			data = serializer.validated_data
			stype = data["schedule_type"]
			try:
				if stype == "crontab":
					pt = scheduler_helpers.create_crontab_task(
						data["task_name"],
						data["schedule"],
						data["task_path"],
						args=data.get("args"),
						kwargs=data.get("kwargs"),
						enabled=data.get("enabled", True),
						description=data.get("description", "")
					)
				elif stype == "interval":
					pt = scheduler_helpers.create_interval_task(
						data["task_name"],
						data["schedule"].get("every"),
						data["schedule"].get("period"),
						data["task_path"],
						args=data.get("args"),
						kwargs=data.get("kwargs"),
						enabled=data.get("enabled", True),
						description=data.get("description", "")
					)
				elif stype == "clocked":
					pt = scheduler_helpers.create_clocked_task(
						data["task_name"],
						data["schedule"].get("clocked_time"),
						data["task_path"],
						args=data.get("args"),
						kwargs=data.get("kwargs"),
						enabled=data.get("enabled", True),
						description=data.get("description", "")
					)
				else:
					return Response({"error": "Invalid schedule_type"}, status=400)
				return Response({"id": pt.id, "name": pt.name}, status=201)
			except Exception as e:
				return Response({"error": str(e)}, status=400)
		return Response(serializer.errors, status=400)


class ScheduledTasksListView(APIView):
	def get(self, request):
		tasks = scheduler_helpers.list_scheduled_tasks()
		data = [
			{
				"id": t.id,
				"name": t.name,
				"task": t.task,
				"enabled": t.enabled,
				"last_run_at": t.last_run_at,
				"one_off": t.one_off,
				"description": t.description,
			}
			for t in tasks
		]
		return Response(data)


class CancelTaskView(APIView):
	def post(self, request, task_id=None):
		if not task_id:
			serializer = CancelTaskSerializer(data=request.data)
			if serializer.is_valid():
				task_id = serializer.validated_data["task_id"]
			else:
				return Response(serializer.errors, status=400)
		success = scheduler_helpers.delete_task(task_id)
		if success:
			return Response({"status": "deleted"})
		return Response({"error": "Task not found"}, status=404)


class TaskHistoryView(APIView):
	def get(self, request, task_id):
		history = scheduler_helpers.get_task_history(task_id)
		data = [
			{
				"id": h.id,
				"task_name": h.task_name,
				"status": h.status,
				"date_done": h.date_done,
				"result": h.result,
			}
			for h in history
		]
		return Response(data)
