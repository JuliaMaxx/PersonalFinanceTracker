import os
import socket
from django.db import connection
from django.http import JsonResponse

def live(request):
    return JsonResponse({"status": "ok"})

def ready(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        return JsonResponse({"status": "database unavailable"}, status=503)
    return JsonResponse({"status": "ready", "pod": socket.gethostname(),
                         "version": os.environ.get("LAB_VERSION", "v1")})
