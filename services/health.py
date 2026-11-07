from django.db import connection
from django.http import JsonResponse


def health(request):
    """Liveness probe that also confirms the database answers."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        database = "ok"
    except Exception:
        database = "unavailable"
    ok = database == "ok"
    return JsonResponse({"status": "ok" if ok else "degraded", "database": database}, status=200 if ok else 503)
