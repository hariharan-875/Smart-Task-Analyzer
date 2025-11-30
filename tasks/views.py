from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import generics
from django.shortcuts import render
from .models import Task
from .serializers import TaskSerializer
from .scoring import score_task
from datetime import date

def index(request):
    return render(request, 'tasks/index.html')

class TaskListCreate(generics.ListCreateAPIView):
    queryset = Task.objects.all().order_by('-created_at')
    serializer_class = TaskSerializer

class TaskRetrieveUpdateDelete(generics.RetrieveUpdateDestroyAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

class AnalyzeAPIView(APIView):
    def post(self, request):
        payload_tasks = request.data.get('tasks')
        today = date.today()
        scored = []

        if isinstance(payload_tasks, list):
            for t in payload_tasks:
                r = score_task(t, today=today)
                out = dict(t)
                out['_score'] = r['score']
                out['_explanation'] = r['explanation']
                out['_raw'] = r.get('raw', {})
                scored.append(out)
        else:
            qs = Task.objects.all()
            for t in qs:
                data = TaskSerializer(t).data
                r = score_task(data, today=today)
                data['_score'] = r['score']
                data['_explanation'] = r['explanation']
                scored.append(data)

        scored_sorted = sorted(scored, key=lambda x: x['_score'], reverse=True)
        return Response({'results': scored_sorted})

class SuggestAPIView(APIView):
    def post(self, request):
        payload_tasks = request.data.get('tasks')
        today = date.today()
        scored = []

        if isinstance(payload_tasks, list):
            for t in payload_tasks:
                r = score_task(t, today=today)
                out = dict(t)
                out['_score'] = r['score']
                out['_explanation'] = r['explanation']
                scored.append(out)
        else:
            qs = Task.objects.all()
            for t in qs:
                data = TaskSerializer(t).data
                r = score_task(data, today=today)
                data['_score'] = r['score']
                data['_explanation'] = r['explanation']
                scored.append(data)

        scored_sorted = sorted(scored, key=lambda x: x['_score'], reverse=True)
        top = scored_sorted[:3]

        if not top:
            text = 'No tasks available.'
        else:
            lines = []
            for i, tt in enumerate(top, start=1):
                title = tt.get('title', 'Untitled')
                reasons = tt.get('_explanation', '')
                lines.append(f"{i}. {title} — {reasons}")
            text = 'Top tasks for today:\n' + '\n'.join(lines)

        return Response({'top': top, 'suggestion': text})
