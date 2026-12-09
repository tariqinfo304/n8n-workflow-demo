
import logging
import requests

from django.conf import settings
from rest_framework import viewsets

from .models import Task
from .serializers import TaskSerializer

logger = logging.getLogger(__name__)


class TaskViewSet(viewsets.ModelViewSet):

    queryset = Task.objects.all().order_by('-created_at')
    serializer_class = TaskSerializer

    def perform_create(self, serializer):
        # Save task in database
        task = serializer.save()

        # Prepare webhook payload
        payload = {
            "event": "task.created",
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "priority": task.priority,
            "status": task.status,
            "due_date": str(task.due_date) if task.due_date else None
        }

        # Send data to n8n
        try:
            response = requests.post(
                settings.N8N_WEBHOOK_URL,
                json=payload,
                timeout=10
            )

            response.raise_for_status()
            print("Successfully triggered n8n workflow!")

        except requests.RequestException as error:
            print(f"n8n webhook failed: {error}")
