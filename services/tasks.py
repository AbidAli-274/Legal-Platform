import logging
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.utils import timezone

from jobs.models import JobDetail, JobLink

logger = logging.getLogger(__name__)


@shared_task()
def scrape_all_job_listing_pages():
    """
    Celery task to scrape all job listing pages and save job links to the database.
    """
    import logging
    from jobs.models import JobListingPage, JobLink
    from services.job_listing.job_scrapper.job_scrapper_module import scrape_job_listing_page_to_model
    logger = logging.getLogger(__name__)

    # Get all JobListingPages with status 'job-listed' and processing_status 'pending'
    job_listing_pages = JobListingPage.objects.filter(
        status='job-listed',
        processing_status='pending'
    )
    logger.info(f"Found {job_listing_pages.count()} job listing pages to process.")
    
    processed = 0
    success_count = 0
    error_count = 0
    
    for page in job_listing_pages:
        try:
            logger.info(f"Processing JobListingPage {page.id} ({page.job_listing_page_link})")
            
            # Update processing status to in_progress
            page.update_processing_status('in_progress')
            
            # Check if already has job links
            if JobLink.objects.filter(job_listing_page=page).exists():
                logger.info(f"JobListingPage {page.id} already has job links, skipping")
                page.update_processing_status('completed')
                continue
            
            # Run the scraper
            scrape_job_listing_page_to_model(page)
            
            # Check if job links were created
            job_links_count = JobLink.objects.filter(job_listing_page=page).count()
            if job_links_count > 0:
                logger.info(f"Successfully created {job_links_count} job links for JobListingPage {page.id}")
                page.update_processing_status('completed')
                success_count += 1
            else:
                logger.warning(f"No job links created for JobListingPage {page.id}")
                page.update_processing_status('failed', "No job links found")
                error_count += 1
            
            processed += 1
            
        except Exception as e:
            logger.error(f"Error processing JobListingPage {page.id}: {e}", exc_info=True)
            page.update_processing_status('failed', str(e))
            error_count += 1
            processed += 1
    
    logger.info(f"Completed scraping job listing pages. Processed: {processed}, Success: {success_count}, Errors: {error_count}")
    
    return {
        'status': 'completed',
        'processed_count': processed,
        'success_count': success_count,
        'error_count': error_count
    }
    


@shared_task
def cleanup_old_jobs(test_minutes=None):
    """
    Cron job task that deletes jobs older than 2 months.
    This task:
    1. Calculates the cutoff date (2 months ago, or custom timeframe for testing)
    2. Deletes old JobDetail records
    3. Deletes old JobLink records
    4. Logs the cleanup results
    Note: JobListingPage and CareerLink records are preserved
    
    Args:
        test_minutes (int, optional): For testing only - delete records older than X minutes
    """
    logger.info("Starting cleanup of old jobs")

    try:
        # Calculate cutoff date
        if test_minutes:
            cutoff_date = timezone.now() - timedelta(minutes=test_minutes)
            logger.info(f"🧪 TEST MODE: Deleting jobs older than {test_minutes} minutes (cutoff: {cutoff_date})")
        else:
            cutoff_date = timezone.now() - timedelta(days=settings.JOB_RETENTION_DAYS)
            logger.info(f"PRODUCTION MODE: Deleting jobs older than {cutoff_date}")

        # Track deletion statistics
        deletion_stats = {
            "job_details": 0,
            "job_links": 0,
            "total_deleted": 0,
        }

        # Delete old JobDetail records
        logger.info("Deleting old JobDetail records")
        job_details_deleted = JobDetail.objects.filter(
            created_at__lt=cutoff_date
        ).delete()
        deletion_stats["job_details"] = job_details_deleted[0] if job_details_deleted[0] else 0
        logger.info(f"Deleted {deletion_stats['job_details']} old JobDetail records")

        # Delete old JobLink records
        logger.info("Deleting old JobLink records")
        job_links_deleted = JobLink.objects.filter(
            created_at__lt=cutoff_date
        ).delete()
        deletion_stats["job_links"] = job_links_deleted[0] if job_links_deleted[0] else 0
        logger.info(f"Deleted {deletion_stats['job_links']} old JobLink records")

        # Calculate total deletions
        deletion_stats["total_deleted"] = (
            deletion_stats["job_details"] +
            deletion_stats["job_links"]
        )

        logger.info("=== CLEANUP SUMMARY ===")
        logger.info(f"JobDetail records deleted: {deletion_stats['job_details']}")
        logger.info(f"JobLink records deleted: {deletion_stats['job_links']}")
        logger.info(f"Total records deleted: {deletion_stats['total_deleted']}")
        logger.info("Note: JobListingPage and CareerLink records were preserved")

        logger.info("Cleanup of old jobs completed successfully")

        return {
            "status": "completed",
            "cutoff_date": cutoff_date.isoformat(),
            "deletion_stats": deletion_stats,
            "message": f"Successfully deleted {deletion_stats['total_deleted']} old job records",
        }

    except Exception as e:
        logger.error(f"Cleanup of old jobs failed: {str(e)}", exc_info=True)
        return {
            "status": "failed",
            "error_message": str(e),
            "message": "Cleanup of old jobs failed",
        }


@shared_task()
def run_weekly_services():
    """Run the weekly pipeline and record the outcome in a ServiceRun."""
    from services.models import ServiceRun

    if ServiceRun.objects.filter(status=ServiceRun.Status.RUNNING).exists():
        logger.warning("Weekly services skipped: another run is still in progress")
        return {"status": "skipped", "reason": "run_in_progress"}

    run = ServiceRun.objects.create()
    try:
        result = scrape_all_job_listing_pages()
        run.job_links_extracted = result.get("success_count", 0)
        run.error_count = result.get("error_count", 0)
        run.save(update_fields=["job_links_extracted", "error_count"])
        run.mark_completed(ServiceRun.Status.COMPLETED)
    except Exception as exc:
        logger.error("Weekly services failed: %s", exc, exc_info=True)
        run.error_message = str(exc)
        run.save(update_fields=["error_message"])
        run.mark_completed(ServiceRun.Status.FAILED)
        raise
    return {"run_id": run.id, "status": run.status, **result}
