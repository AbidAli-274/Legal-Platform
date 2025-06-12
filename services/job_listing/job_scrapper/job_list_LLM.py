import openai
from typing import List, Optional
import logging
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
import time
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# List of firm URLs to scrape
FIRM_URLS = [
    "https://www.blankrome.com/lateral-associates",
    "https://recruiting.ultipro.com/BUC1009BUINR/JobBoard/370eefba-6ccf-497a-ad28-b4b1868b168f/?q=&o=postedDateDesc",
    "https://www.calfee.com/careers-current-opportunities",
    "https://www.connellfoley.com/careers-opportunities",
    "https://www.coleschotz.com/careers/career-opportunities/",
    "https://www.nossaman.com/careers-laterals-judicial-clerks",
    "https://www.bsk.com/careers/law-students",
    "https://www.dilworthlaw.com/about/careers/current-opportunities/associate-attorney-2/",
    "https://www.bclplaw.com/en-US/careers/overview.html#current",
    "https://www.babstcalland.com/firm/careers/"
]

def fetch_html_content(url: str) -> Optional[str]:
    """
    Fetches HTML content from a given URL using Selenium to ensure all resources are loaded.
    
    Args:
        url (str): The URL to fetch content from
        
    Returns:
        Optional[str]: The HTML content as a string, or None if the request fails
    """
    try:
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")

        driver = webdriver.Chrome(options=options)
        try:
            driver.get(url)
            WebDriverWait(driver, 10).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )

            # Scroll to load dynamic content
            SCROLL_PAUSE_TIME = 1
            last_height = driver.execute_script("return document.body.scrollHeight")

            for _ in range(10):
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(SCROLL_PAUSE_TIME)
                new_height = driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break
                last_height = new_height

            time.sleep(2)  # Final wait after scroll
            html_content = driver.page_source
            return html_content

        finally:
            driver.quit()

    except Exception as e:
        logger.error(f"Error fetching URL {url}: {str(e)}")
        return None

def extract_job_containers_from_html(html_content: str, openai_api_key: str) -> List[str]:
    try:
        openai.api_key = openai_api_key

        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as temp_file:
            temp_file.write(html_content)
            temp_file_path = temp_file.name

        with open(temp_file_path, 'rb') as file:
            upload_response = openai.files.create(
                file=file,
                purpose="assistants"
            )
            file_id = upload_response.id

        assistant = openai.beta.assistants.create(
            name="Job Container Extractor",
            instructions="You are an expert in web scraping and job listing extraction. Your task is to extract distinct job container blocks from HTML content.",
            model="gpt-4-turbo",
            tools=[{"type": "file_search"}]
        )

        thread = openai.beta.threads.create()

        openai.beta.threads.messages.create(
            thread_id=thread.id,
            role="user",
            content=(
                "You are an expert at analyzing web pages to identify job listings. I have uploaded the full HTML of a law firm's careers page. "
                "Please extract all repeating HTML containers that each represent a single job opening. "
                "These containers often include job titles, departments, dates, or links to a job detail page. "
                "Even if there is no full description visible, include containers that clearly follow the same structural pattern as other jobs.\n\n"
                "Return a valid Python list of strings, where each string is one full outer HTML container of a job posting. "
                "Do not include any explanation or markdown, just the raw list of HTML strings."
                "Return the output as a plain text string, where each job container's full outer HTML is separated by the token \"*****\" (five asterisks on a new line). "
                "Return all of the job containers in the source HTML, do not skip any."
            ),
            attachments=[
                {
                    "file_id": file_id,
                    "tools": [{"type": "file_search"}]
                }
            ]
        )

        run = openai.beta.threads.runs.create(
            thread_id=thread.id,
            assistant_id=assistant.id
        )

        logger.info(f"Uploaded file ID: {file_id}")

        while True:
            run_status = openai.beta.threads.runs.retrieve(
                thread_id=thread.id,
                run_id=run.id
            )
            if run_status.status == 'completed':
                break
            elif run_status.status in ['failed', 'cancelled', 'expired']:
                raise Exception(f"Run failed with status: {run_status.status}")
            time.sleep(1)

        messages = openai.beta.threads.messages.list(thread_id=thread.id)
        result_text = messages.data[0].content[0].text.value

        os.unlink(temp_file_path)
        openai.beta.assistants.delete(assistant.id)
        openai.beta.threads.delete(thread.id)

        result_list = [item.strip() for item in result_text.split('*****') if item.strip()]
        return result_list

    except Exception as e:
        logger.error(f"Error in extract_job_containers_from_html: {str(e)}")
        return []

def save_results_to_file(results: dict, filename: str = None):
    """
    Save scraping results to a text file.
    
    Args:
        results (dict): Dictionary with firm URLs as keys and job containers as values
        filename (str): Optional filename, defaults to timestamped file
    """
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"job_scraping_results_{timestamp}.txt"
    
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("="*80 + "\n")
            f.write("LAW FIRM JOB SCRAPING RESULTS\n")
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("="*80 + "\n\n")
            
            for url, job_containers in results.items():
                f.write(f"FIRM URL: {url}\n")
                f.write("-"*60 + "\n")
                
                if not job_containers:
                    f.write("No job containers found or error occurred.\n\n")
                else:
                    f.write(f"Found {len(job_containers)} job containers:\n\n")
                    
                    for i, job_html in enumerate(job_containers, 1):
                        f.write(f"--- Job {i} ---\n")
                        f.write(job_html)
                        f.write("\n" + "."*40 + "\n\n")
                
                f.write("="*80 + "\n\n")
        
        logger.info(f"Results saved to: {filename}")
        return filename
        
    except Exception as e:
        logger.error(f"Error saving results to file: {str(e)}")
        return None

def process_single_firm(url: str, openai_api_key: str) -> List[str]:
    """
    Process a single firm URL and return job containers.
    
    Args:
        url (str): The firm URL to process
        openai_api_key (str): OpenAI API key
        
    Returns:
        List[str]: List of job container HTML strings
    """
    logger.info(f"Processing firm: {url}")
    
    html_content = fetch_html_content(url)
    if not html_content:
        logger.error(f"Failed to fetch HTML content for {url}")
        return []
    
    job_containers = extract_job_containers_from_html(html_content, openai_api_key)
    logger.info(f"Extracted {len(job_containers)} job containers from {url}")
    
    return job_containers

def process_all_firms(firm_urls: List[str], openai_api_key: str) -> dict:
    """
    Process all firms and return results.
    
    Args:
        firm_urls (List[str]): List of firm URLs to process
        openai_api_key (str): OpenAI API key
        
    Returns:
        dict: Dictionary with URLs as keys and job containers as values
    """
    results = {}
    total_firms = len(firm_urls)
    
    logger.info(f"Starting to process {total_firms} firms...")
    
    for i, url in enumerate(firm_urls, 1):
        logger.info(f"Processing firm {i}/{total_firms}: {url}")
        
        try:
            job_containers = process_single_firm(url, openai_api_key)
            results[url] = job_containers
            
            # Add a small delay between requests to be respectful
            if i < total_firms:
                time.sleep(2)
                
        except Exception as e:
            logger.error(f"Error processing {url}: {str(e)}")
            results[url] = []
    
    logger.info(f"Completed processing all {total_firms} firms")
    return results

def main():
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "") 
    if not OPENAI_API_KEY:
        logger.error("OPENAI_API_KEY not found in environment variables")
        return

    # Process all firms
    results = process_all_firms(FIRM_URLS, OPENAI_API_KEY)
    
    # Save results to file
    output_file = save_results_to_file(results)
    if output_file:
        logger.info(f"All results saved to: {output_file}")
    
    # Display summary
    total_jobs = sum(len(containers) for containers in results.values())
    successful_firms = sum(1 for containers in results.values() if containers)
    
    logger.info("="*50)
    logger.info("SCRAPING SUMMARY:")
    logger.info(f"Total firms processed: {len(FIRM_URLS)}")
    logger.info(f"Successful firms: {successful_firms}")
    logger.info(f"Total job containers found: {total_jobs}")
    logger.info("="*50)
    
    # Also display individual results for immediate viewing
    for url, job_containers in results.items():
        logger.info(f"\nFirm url: {url}")
        logger.info(f"Extracted {len(job_containers)} job containers")
        for i, job_html in enumerate(job_containers, 1):
            logger.info(f"\n--- Job {i} ---\n{job_html}\n")

if __name__ == "__main__":
    main()