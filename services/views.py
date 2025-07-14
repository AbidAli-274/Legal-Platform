from django.http import JsonResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework import serializers
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import logging
from services.tasks import cleanup_old_jobs, run_weekly_services
from .models import ServiceRun

logger = logging.getLogger(__name__)


@api_view(['GET'])
@swagger_auto_schema(
    operation_description="Get comprehensive status and statistics about weekly service runs. Shows latest run details, run statistics, and recent run history.",
    responses={
        200: openapi.Response(
            description="Weekly service status retrieved successfully",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "status": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Response status",
                        example="success"
                    ),
                    "data": openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        description="Service run data",
                        properties={
                            "latest_run": openapi.Schema(
                                type=openapi.TYPE_OBJECT,
                                description="Latest service run details",
                                properties={
                                    "run_number": openapi.Schema(
                                        type=openapi.TYPE_INTEGER,
                                        description="Service run number",
                                        example=42
                                    ),
                                    "status": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        description="Run status",
                                        example="completed"
                                    ),
                                    "started_at": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        format=openapi.FORMAT_DATETIME,
                                        description="Run start time",
                                        example="2024-03-01T10:00:00Z"
                                    ),
                                    "completed_at": openapi.Schema(
                                        type=openapi.TYPE_STRING,
                                        format=openapi.FORMAT_DATETIME,
                                        description="Run completion time",
                                        example="2024-03-01T12:00:00Z"
                                    ),
                                    "total_job_links_processed": openapi.Schema(
                                        type=openapi.TYPE_INTEGER,
                                        description="Total job links processed",
                                        example=1500
                                    ),
                                    "total_job_details_analyzed": openapi.Schema(
                                        type=openapi.TYPE_INTEGER,
                                        description="Total job details analyzed",
                                        example=1400
                                    ),
                                    "total_errors": openapi.Schema(
                                        type=openapi.TYPE_INTEGER,
                                        description="Total errors encountered",
                                        example=12
                                    ),
                                }
                            ),
                            "statistics": openapi.Schema(
                                type=openapi.TYPE_OBJECT,
                                description="Overall service run statistics",
                                properties={
                                    "total_runs": openapi.Schema(
                                        type=openapi.TYPE_INTEGER,
                                        description="Total service runs",
                                        example=42
                                    ),
                                    "completed_runs": openapi.Schema(
                                        type=openapi.TYPE_INTEGER,
                                        description="Completed service runs",
                                        example=38
                                    ),
                                    "failed_runs": openapi.Schema(
                                        type=openapi.TYPE_INTEGER,
                                        description="Failed service runs",
                                        example=3
                                    ),
                                    "in_progress_runs": openapi.Schema(
                                        type=openapi.TYPE_INTEGER,
                                        description="Currently in progress",
                                        example=1
                                    ),
                                }
                            ),
                            "recent_runs": openapi.Schema(
                                type=openapi.TYPE_ARRAY,
                                description="Recent service runs (last 10)",
                                items=openapi.Schema(
                                    type=openapi.TYPE_OBJECT,
                                    properties={
                                        "run_number": openapi.Schema(type=openapi.TYPE_INTEGER),
                                        "status": openapi.Schema(type=openapi.TYPE_STRING),
                                        "started_at": openapi.Schema(type=openapi.TYPE_STRING, format=openapi.FORMAT_DATETIME),
                                        "completed_at": openapi.Schema(type=openapi.TYPE_STRING, format=openapi.FORMAT_DATETIME),
                                        "total_job_links_processed": openapi.Schema(type=openapi.TYPE_INTEGER),
                                        "total_job_details_analyzed": openapi.Schema(type=openapi.TYPE_INTEGER),
                                        "total_errors": openapi.Schema(type=openapi.TYPE_INTEGER),
                                    }
                                )
                            ),
                        }
                    ),
                }
            )
        ),
        500: openapi.Response(
            description="Internal server error",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "status": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Error status",
                        example="error"
                    ),
                    "message": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Error message",
                        example="Error message details"
                    ),
                }
            )
        )
    },
    tags=["Weekly Services"]
)
def get_weekly_services_status(request):
    """
    View to get the status of all weekly service runs
    """
    try:
        # Get the latest run
        latest_run = ServiceRun.objects.order_by("-run_number").first()

        # Get recent runs (last 10)
        recent_runs = ServiceRun.objects.order_by("-run_number")[:10]

        # Get run statistics
        total_runs = ServiceRun.objects.count()
        completed_runs = ServiceRun.objects.filter(status="completed").count()
        failed_runs = ServiceRun.objects.filter(status="failed").count()
        in_progress_runs = ServiceRun.objects.filter(status="in_progress").count()

        response_data = {
            "latest_run": (
                {
                    "run_number": latest_run.run_number if latest_run else None,
                    "status": latest_run.status if latest_run else None,
                    "started_at": (
                        latest_run.started_at.isoformat() if latest_run and latest_run.started_at else None
                    ),
                    "completed_at": (
                        latest_run.completed_at.isoformat() if latest_run and latest_run.completed_at else None
                    ),
                    "total_job_links_processed": (
                        latest_run.total_job_links_processed if latest_run else 0
                    ),
                    "total_job_details_analyzed": (
                        latest_run.total_job_details_analyzed if latest_run else 0
                    ),
                    "total_errors": latest_run.total_errors if latest_run else 0,
                }
                if latest_run
                else None
            ),
            "statistics": {
                "total_runs": total_runs,
                "completed_runs": completed_runs,
                "failed_runs": failed_runs,
                "in_progress_runs": in_progress_runs,
            },
            "recent_runs": [
                {
                    "run_number": run.run_number,
                    "status": run.status,
                    "started_at": run.started_at.isoformat() if run.started_at else None,
                    "completed_at": (
                        run.completed_at.isoformat() if run.completed_at else None
                    ),
                    "total_job_links_processed": run.total_job_links_processed,
                    "total_job_details_analyzed": run.total_job_details_analyzed,
                    "total_errors": run.total_errors,
                }
                for run in recent_runs
            ],
        }

        return Response({"status": "success", "data": response_data})

    except Exception as e:
        logger.error(f"Error getting weekly services status: {str(e)}")
        return Response({"status": "error", "message": str(e)}, status=500)


@api_view(['POST'])
@swagger_auto_schema(
    operation_description="Manually trigger a weekly service run that processes job links and analyzes job details. This runs the full weekly processing pipeline including job link extraction and job detail analysis.",
    request_body=openapi.Schema(
        type=openapi.TYPE_OBJECT,
        properties={},
        description="No request body required"
    ),
    responses={
        200: openapi.Response(
            description="Weekly service run queued successfully",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "status": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Response status",
                        example="success"
                    ),
                    "message": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Success message",
                        example="Manual service run queued"
                    ),
                    "task_id": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Celery task ID",
                        example="abc123-def456-ghi789"
                    ),
                }
            )
        ),
        400: openapi.Response(
            description="Bad request - run already in progress",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "status": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Error status",
                        example="error"
                    ),
                    "message": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Error message",
                        example="Run #42 is already in progress"
                    ),
                }
            )
        ),
        500: openapi.Response(
            description="Internal server error",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "status": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Error status",
                        example="error"
                    ),
                    "message": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Error message",
                        example="Error message details"
                    ),
                }
            )
        )
    },
    tags=["Weekly Services"]
)
def trigger_weekly_services(request):
    """
    View to manually trigger a weekly service run
    """
    try:
        from services.tasks import run_weekly_services

        # Check if there's already a run in progress
        in_progress_run = ServiceRun.objects.filter(status="in_progress").first()
        if in_progress_run:
            return Response(
                {
                    "status": "error",
                    "message": f"Run #{in_progress_run.run_number} is already in progress",
                },
                status=400,
            )

        # Queue the task
        task = run_weekly_services.delay()

        return Response(
            {
                "status": "success",
                "message": "Manual service run queued",
                "task_id": task.id,
            }
        )

    except Exception as e:
        logger.error(f"Error triggering weekly services: {str(e)}")
        return Response({"status": "error", "message": str(e)}, status=500)


@api_view(['POST'])
@swagger_auto_schema(
    operation_description="🧪 FORCE ENDPOINT: Immediately trigger a weekly service run bypassing the normal scheduling. This will force-start the weekly processing pipeline even if another run is in progress.",
    request_body=openapi.Schema(
        type=openapi.TYPE_OBJECT,
        properties={},
        description="No request body required"
    ),
    responses={
        200: openapi.Response(
            description="Weekly service run forced successfully",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "status": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Response status",
                        example="success"
                    ),
                    "message": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Success message",
                        example="Weekly service run forced"
                    ),
                    "task_id": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Celery task ID",
                        example="abc123-def456-ghi789"
                    ),
                    "force_mode": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates this is a forced run",
                        example=True
                    ),
                    "warning": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Warning message about forced execution",
                        example="Forced run may cause conflicts with existing runs"
                    ),
                }
            )
        ),
        500: openapi.Response(
            description="Internal server error",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "status": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Error status",
                        example="error"
                    ),
                    "message": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Error message",
                        example="Error message details"
                    ),
                }
            )
        )
    },
    tags=["Weekly Services"]
)
def force_weekly_services(request):
    """
    View to force trigger a weekly service run (bypassing normal checks)
    """
    try:
        from services.tasks import run_weekly_services

        # Check if there's already a run in progress (for warning only)
        in_progress_run = ServiceRun.objects.filter(status="in_progress").first()
        warning_message = None
        if in_progress_run:
            warning_message = f"Forced run while Run #{in_progress_run.run_number} is in progress - may cause conflicts"

        # Queue the task regardless of existing runs
        task = run_weekly_services.delay()

        response_data = {
            "status": "success",
            "message": "Weekly service run forced",
            "task_id": task.id,
            "force_mode": True,
        }

        if warning_message:
            response_data["warning"] = warning_message

        return Response(response_data)

    except Exception as e:
        logger.error(f"Error forcing weekly services: {str(e)}")
        return Response({"status": "error", "message": str(e)}, status=500)


@api_view(['POST'])
@swagger_auto_schema(
    operation_description="Manually trigger cleanup of old jobs (older than 2 months). This will delete JobDetail and JobLink records while preserving JobListingPage and CareerLink records.",
    request_body=openapi.Schema(
        type=openapi.TYPE_OBJECT,
        properties={},
        description="No request body required"
    ),
    responses={
        200: openapi.Response(
            description="Cleanup task queued successfully",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "status": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Response status",
                        example="success"
                    ),
                    "message": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Success message",
                        example="Old jobs cleanup queued"
                    ),
                    "task_id": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Celery task ID",
                        example="abc123-def456-ghi789"
                    ),
                }
            )
        ),
        500: openapi.Response(
            description="Internal server error",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "status": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Error status",
                        example="error"
                    ),
                    "message": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Error message",
                        example="Error message details"
                    ),
                }
            )
        )
    },
    tags=["Cleanup Management"]
)
def trigger_cleanup_old_jobs(request):
    """
    View to manually trigger cleanup of old jobs
    """
    try:
        from services.tasks import cleanup_old_jobs

        # Queue the cleanup task
        task = cleanup_old_jobs.delay()

        return Response(
            {
                "status": "success",
                "message": "Old jobs cleanup queued",
                "task_id": task.id,
            },
            status=status.HTTP_200_OK
        )

    except Exception as e:
        logger.error(f"Error triggering cleanup: {str(e)}")
        return Response(
            {"status": "error", "message": str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@swagger_auto_schema(
    operation_description="Get statistics about cleanup operations. Shows current data distribution by age and calculates what would be deleted in the next cleanup (records older than 2 months).",
    responses={
        200: openapi.Response(
            description="Cleanup statistics retrieved successfully",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "status": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Response status",
                        example="success"
                    ),
                    "job_details": openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        description="JobDetail statistics",
                        properties={
                            "total": openapi.Schema(
                                type=openapi.TYPE_INTEGER,
                                description="Total JobDetail records",
                                example=1000
                            ),
                            "older_than_2_months": openapi.Schema(
                                type=openapi.TYPE_INTEGER,
                                description="Records older than 2 months",
                                example=200
                            ),
                            "older_than_1_month": openapi.Schema(
                                type=openapi.TYPE_INTEGER,
                                description="Records older than 1 month",
                                example=400
                            ),
                            "older_than_1_week": openapi.Schema(
                                type=openapi.TYPE_INTEGER,
                                description="Records older than 1 week",
                                example=800
                            ),
                            "last_7_days": openapi.Schema(
                                type=openapi.TYPE_INTEGER,
                                description="Records from last 7 days",
                                example=200
                            ),
                        }
                    ),
                    "job_links": openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        description="JobLink statistics",
                        properties={
                            "total": openapi.Schema(
                                type=openapi.TYPE_INTEGER,
                                description="Total JobLink records",
                                example=5000
                            ),
                            "older_than_2_months": openapi.Schema(
                                type=openapi.TYPE_INTEGER,
                                description="Records older than 2 months",
                                example=1000
                            ),
                            "older_than_1_month": openapi.Schema(
                                type=openapi.TYPE_INTEGER,
                                description="Records older than 1 month",
                                example=2000
                            ),
                            "older_than_1_week": openapi.Schema(
                                type=openapi.TYPE_INTEGER,
                                description="Records older than 1 week",
                                example=4000
                            ),
                            "last_7_days": openapi.Schema(
                                type=openapi.TYPE_INTEGER,
                                description="Records from last 7 days",
                                example=1000
                            ),
                        }
                    ),
                    "cleanup_impact": openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        description="What would be deleted in next cleanup",
                        properties={
                            "job_details_to_delete": openapi.Schema(
                                type=openapi.TYPE_INTEGER,
                                description="JobDetail records to be deleted",
                                example=200
                            ),
                            "job_links_to_delete": openapi.Schema(
                                type=openapi.TYPE_INTEGER,
                                description="JobLink records to be deleted",
                                example=1000
                            ),
                            "total_to_delete": openapi.Schema(
                                type=openapi.TYPE_INTEGER,
                                description="Total records to be deleted",
                                example=1200
                            ),
                            "cutoff_date": openapi.Schema(
                                type=openapi.TYPE_STRING,
                                format=openapi.FORMAT_DATETIME,
                                description="Cutoff date for deletion (2 months ago)",
                                example="2024-01-01T00:00:00Z"
                            ),
                        }
                    ),
                    "timestamp": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        format=openapi.FORMAT_DATETIME,
                        description="Timestamp when statistics were generated",
                        example="2024-03-01T12:00:00Z"
                    ),
                }
            )
        ),
        500: openapi.Response(
            description="Internal server error",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "status": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Error status",
                        example="error"
                    ),
                    "message": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Error message",
                        example="Error message details"
                    ),
                }
            )
        )
    },
    tags=["Cleanup Management"]
)
def get_cleanup_status(request):
    """
    View to get the status of cleanup operations
    """
    try:
        from jobs.models import JobDetail, JobLink
        from django.utils import timezone
        from datetime import timedelta

        # Calculate counts for different time periods
        now = timezone.now()
        two_months_ago = now - timedelta(days=60)
        one_month_ago = now - timedelta(days=30)
        one_week_ago = now - timedelta(days=7)

        # JobDetail statistics
        job_details_stats = {
            "total": JobDetail.objects.count(),
            "older_than_2_months": JobDetail.objects.filter(
                created_at__lt=two_months_ago
            ).count(),
            "older_than_1_month": JobDetail.objects.filter(
                created_at__lt=one_month_ago
            ).count(),
            "older_than_1_week": JobDetail.objects.filter(
                created_at__lt=one_week_ago
            ).count(),
            "last_7_days": JobDetail.objects.filter(
                created_at__gte=one_week_ago
            ).count(),
        }

        # JobLink statistics
        job_links_stats = {
            "total": JobLink.objects.count(),
            "older_than_2_months": JobLink.objects.filter(
                created_at__lt=two_months_ago
            ).count(),
            "older_than_1_month": JobLink.objects.filter(
                created_at__lt=one_month_ago
            ).count(),
            "older_than_1_week": JobLink.objects.filter(
                created_at__lt=one_week_ago
            ).count(),
            "last_7_days": JobLink.objects.filter(
                created_at__gte=one_week_ago
            ).count(),
        }

        # Calculate what would be deleted
        cleanup_impact = {
            "job_details_to_delete": job_details_stats["older_than_2_months"],
            "job_links_to_delete": job_links_stats["older_than_2_months"],
            "total_to_delete": job_details_stats["older_than_2_months"] + job_links_stats["older_than_2_months"],
            "cutoff_date": two_months_ago.isoformat(),
        }

        return Response(
            {
                "status": "success",
                "job_details": job_details_stats,
                "job_links": job_links_stats,
                "cleanup_impact": cleanup_impact,
                "timestamp": now.isoformat(),
            },
            status=status.HTTP_200_OK
        )

    except Exception as e:
        logger.error(f"Error getting cleanup status: {str(e)}")
        return Response(
            {"status": "error", "message": str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@swagger_auto_schema(
    operation_description="🧪 TEST ENDPOINT: Trigger cleanup with custom timeframe for instant deletion purposes. Use this to test cleanup functionality with shorter timeframes.",
    manual_parameters=[
        openapi.Parameter(
            'test_minutes', 
            openapi.IN_QUERY, 
            description="Delete records older than X minutes (for testing). Defaults to 1 minute if not provided.", 
            type=openapi.TYPE_INTEGER,
            required=False,
            minimum=1,
            default=1,
            example=1
        ),
    ],
    responses={
        200: openapi.Response(
            description="Test cleanup task queued successfully",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "status": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Response status",
                        example="success"
                    ),
                    "message": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Success message",
                        example="Test cleanup queued for records older than 1 minutes"
                    ),
                    "task_id": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Celery task ID",
                        example="abc123-def456-ghi789"
                    ),
                    "test_mode": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates this is a test run",
                        example=True
                    ),
                    "test_minutes": openapi.Schema(
                        type=openapi.TYPE_INTEGER,
                        description="Minutes used for testing",
                        example=1
                    ),
                }
            )
        ),
        400: openapi.Response(
            description="Invalid request - test_minutes required",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "status": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Error status",
                        example="error"
                    ),
                    "message": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="Error message",
                        example="test_minutes parameter is required"
                    ),
                }
            )
        ),
        500: openapi.Response(description="Internal server error")
    },
    tags=["Cleanup Management"]
)
def trigger_cleanup_force(request):
    """
    🧪 TEST ENDPOINT: Trigger cleanup with custom timeframe for testing
    """
    try:
        # Get test_minutes from query parameters, default to 1 if not provided
        test_minutes = request.GET.get('test_minutes', '1')
        
        try:
            test_minutes = int(test_minutes)
            if test_minutes < 1:
                raise ValueError("Must be positive")
        except (ValueError, TypeError):
            return Response(
                {
                    "status": "error",
                    "message": "test_minutes must be a positive integer"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Queue the cleanup task with custom timeframe
        from services.tasks import cleanup_old_jobs
        task = cleanup_old_jobs.delay(test_minutes=test_minutes)

        return Response(
            {
                "status": "success",
                "message": f"Test cleanup queued for records older than {test_minutes} minutes",
                "task_id": task.id,
                "test_mode": True,
                "test_minutes": test_minutes,
                "warning": "⚠️  This is a TEST MODE cleanup. Use with caution!"
            },
            status=status.HTTP_200_OK
        )

    except Exception as e:
        logger.error(f"Error triggering test cleanup: {str(e)}")
        return Response(
            {"status": "error", "message": str(e)}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
