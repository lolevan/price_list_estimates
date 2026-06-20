from celery.result import AsyncResult
from rest_framework.response import Response
from rest_framework.views import APIView


class TaskStatusAPIView(APIView):
    def get(self, request, task_id):
        result = AsyncResult(task_id)
        return Response({
            'task_id': task_id,
            'state': result.state,
            'result': result.result if result.successful() else None,
            'error': str(result.result) if result.failed() else '',
        })
