from celery import shared_task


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
    
