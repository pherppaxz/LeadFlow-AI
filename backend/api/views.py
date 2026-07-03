from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.db import connection
from django.conf import settings
import redis

@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    health_status = {
        'status': 'healthy',
        'database': 'unhealthy',
        'cache': 'unhealthy'
    }
    
    # Check Database connection
    try:
        connection.ensure_connection()
        health_status['database'] = 'healthy'
    except Exception as e:
        health_status['database'] = f'unhealthy: {str(e)}'
        health_status['status'] = 'degraded'
        
    # Check Redis/Celery Broker
    try:
        redis_client = redis.from_url(settings.CELERY_BROKER_URL)
        redis_client.ping()
        health_status['cache'] = 'healthy'
    except Exception as e:
        health_status['cache'] = f'unhealthy: {str(e)}'
        # We don't degrade the main status just for Redis, but we report it
        
    return Response(health_status)
