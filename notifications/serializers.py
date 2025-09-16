from rest_framework import serializers

class ScheduleTaskSerializer(serializers.Serializer):
	task_name = serializers.CharField()
	schedule_type = serializers.ChoiceField(choices=["crontab", "interval", "clocked"])
	schedule = serializers.DictField()  # crontab_kwargs, interval_kwargs, or clocked_time
	task_path = serializers.CharField()
	args = serializers.ListField(required=False, default=list)
	kwargs = serializers.DictField(required=False, default=dict)
	enabled = serializers.BooleanField(default=True)
	description = serializers.CharField(required=False, allow_blank=True)

class CancelTaskSerializer(serializers.Serializer):
	task_id = serializers.IntegerField()
