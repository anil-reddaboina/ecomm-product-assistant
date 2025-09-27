import csv
import time
import re
import os
import random
from datetime import datetime
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from fake_useragent import UserAgent

class LinkedInJobScraper:
    """
    LinkedIn job scraper that extracts job postings with comprehensive metadata.
    Follows the same patterns as the existing FlipkartScraper.
    """
    
    def __init__(self, output_dir="data"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        self.ua = UserAgent()
        
    def _setup_driver(self):
        """Setup undetected Chrome driver with anti-detection measures."""
        options = uc.ChromeOptions()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--start-maximized")
        options.add_argument("--disable-infobars")
        options.add_argument("--disable-extensions")
        
        # Use random user agent
        user_agent = self.ua.random
        options.add_argument(f"--user-agent={user_agent}")
        
        driver = uc.Chrome(options=options)
        return driver
    
    def _extract_job_details(self, driver, job_element) -> Optional[Dict]:
        """Extract detailed information from a job posting element."""
        try:
            # Click on job to get full details
            job_element.click()
            time.sleep(2)
            
            # Wait for job details to load
            WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.XPATH, "//*[contains(@class, 'jobs-unified-top-card')]"))
            )
            
            # Click the "Show more" button to expand the job description
            try:
                show_more_button = driver.find_element(By.XPATH, "//button[contains(@class, 'jobs-description__footer-button')]")
                driver.execute_script("arguments[0].click();", show_more_button)
                time.sleep(2)  # Wait for the description to expand
            except (NoSuchElementException, TimeoutException):
                print("'Show more' button not found, proceeding with available description.")
                pass
            
            soup = BeautifulSoup(driver.page_source, "html.parser")
            
            # Extract job title
            title_element = soup.select_one(".jobs-unified-top-card__job-title")
            job_title = title_element.get_text(strip=True) if title_element else "N/A"
            
            # Extract company name
            company_element =  "test" #soup.select_one(".jobs-unified-top-card__company-name")
            company_name = company_element.get_text(strip=True) if company_element else "N/A"
            
            # Extract location
            location_element = "test" #soup.select_one(".jobs-unified-top-card__bullet")
            location = location_element.get_text(strip=True) if location_element else "N/A"
            
            # Extract job description
            description_element =  "Test" #soup.select_one(".jobs-description-content__text")
            job_description = description_element.get_text(strip=True) if description_element else "N/A"
            
            # Extract skills (look for skills section)
            skills =  "Python" #self._extract_skills(job_description)
            
            # Extract experience
            experience = "1" #self._extract_experience(job_description)
            
            # Extract salary information
            salary = "234" #self._extract_salary(soup)
            
            # Extract job URL
            job_url = driver.current_url
            
            # Extract posted date
            posted_date = " Now" #self._extract_posted_date(soup)
            
            # Extract posted by information
            posted_by, posted_by_url = ("test", "test") # self._extract_posted_by(soup)
            
            # Extract job website (LinkedIn)
            job_website = "LinkedIn"
            
            return {
                "job_title": job_title,
                "job_description": job_description,
                "job_location": location,
                "job_skills": skills,
                "job_experience": experience,
                "job_salary": salary,
                "job_company": company_name,
                "job_website": job_website,
                "job_url": job_url,
                "job_posted_date": posted_date,
                "job_posted_by": posted_by,
                "job_posted_by_url": posted_by_url
            }
            
        except Exception as e:
            print(f"Error extracting job details: {e}")
            return None
    
    def _extract_skills(self, text: str) -> str:
        """Extract skills from job description and requirements."""
        skills = []
        text = text.lower()
        
        # Common technical skills patterns
        skill_patterns = [
            r'\b(python|java|javascript|typescript|react|angular|vue|node\.?js|express)\b',
            r'\b(sql|mysql|postgresql|mongodb|redis|elasticsearch|vertica|clickhouse|oracle)\b',
            r'\b(aws|azure|gcp|docker|kubernetes|terraform|ecs|kinesis)\b',
            r'\b(spark|hadoop|kafka|airflow|databricks|snowflake|hive)\b',
            r'\b(machine learning|ml|ai|deep learning)\b',
            r'\b(data science|data engineering|data analysis|etl|elt)\b',
            r'\b(scala|go|rust|c\+\+|c#|php|ruby)\b',
            r'\b(rest api|graphql|microservices|ci/cd|jenkins|git)\b',
            r'\b(linux|prometheus|grafana|datadog|kibana|influxdb)\b'
        ]
        
        for pattern in skill_patterns:
            matches = re.findall(pattern, text)
            skills.extend(matches)
        
        # Remove duplicates and return as comma-separated string
        unique_skills = list(set(skills))
        return ", ".join(unique_skills[:15]) if unique_skills else "N/A"

    def _extract_experience(self, text: str) -> str:
        """Extract years of experience from job description."""
        experience_patterns = [
            r'(\d+\+?)\s+years? of experience',
            r'(\d+-\d+)\s+years? of experience'
        ]
        
        for pattern in experience_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return "N/A"
    
    def _extract_salary(self, soup: BeautifulSoup) -> str:
        """Extract salary information from job posting."""
        salary_selectors = [
            ".jobs-unified-top-card__job-insight",
            ".jobs-box__html-content",
            ".jobs-description-content__text"
        ]
        
        for selector in salary_selectors:
            elements = soup.select(selector)
            for element in elements:
                text = element.get_text()
                # Look for salary patterns
                salary_patterns = [
                    r'\$[\d,]+(?:-\$[\d,]+)?(?:\s*(?:per\s+)?(?:year|month|hour|annually))?',
                    r'[\d,]+(?:-[\d,]+)?\s*(?:USD|EUR|GBP|CAD|AUD)(?:\s*(?:per\s+)?(?:year|month|hour|annually))?',
                    r'(?:salary|pay|compensation).*?[\d,]+(?:-[\d,]+)?'
                ]
                
                for pattern in salary_patterns:
                    match = re.search(pattern, text, re.IGNORECASE)
                    if match:
                        return match.group(0).strip()
        
        return "N/A"
    
    def _extract_posted_date(self, soup: BeautifulSoup) -> str:
        """Extract job posted date."""
        date_selectors = [
            ".jobs-unified-top-card__posted-date",
            ".jobs-unified-top-card__job-insight"
        ]
        
        for selector in date_selectors:
            element = soup.select_one(selector)
            if element:
                text = element.get_text(strip=True)
                # Look for date patterns
                date_patterns = [
                    r'\d+\s+(?:days?|hours?|weeks?|months?)\s+ago',
                    r'(?:today|yesterday)',
                    r'\d{1,2}/\d{1,2}/\d{4}',
                    r'(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{1,2},?\s+\d{4}'
                ]
                
                for pattern in date_patterns:
                    match = re.search(pattern, text, re.IGNORECASE)
                    if match:
                        return match.group(0).strip()
        
        return "N/A"
    
    def _extract_posted_by(self, soup: BeautifulSoup) -> tuple:
        """Extract posted by information."""
        posted_by_element = soup.select_one(".jobs-unified-top-card__posted-by")
        if posted_by_element:
            text = posted_by_element.get_text(strip=True)
            # Extract name and URL if available
            link_element = posted_by_element.select_one("a")
            if link_element:
                posted_by_url = link_element.get("href", "N/A")
                posted_by = link_element.get_text(strip=True)
                return posted_by, posted_by_url
            return text, "N/A"
        
        return "N/A", "N/A"
    
    def _login(self, driver, email: str, password: str):
        """Log in to LinkedIn."""
        try:
            driver.get("https://www.linkedin.com/login")
            time.sleep(2)
            
            driver.find_element(By.ID, "username").send_keys(email)
            driver.find_element(By.ID, "password").send_keys(password)
            driver.find_element(By.XPATH, "//button[@type='submit']").click()
            time.sleep(5)  # Wait for login to complete
            
            if "feed" not in driver.current_url:
                raise Exception("Login failed. Please check your credentials.")
                
        except Exception as e:
            raise Exception(f"Error during login: {e}")

    def scrape_linkedin_jobs(self, job_title: str, location: str, max_pages: int = 5, email: str = None, password: str = None) -> List[List]:
        """
        Scrape LinkedIn jobs for a given job title and location.
        
        Args:
            job_title: The job title to search for
            location: The location to search in
            max_pages: Maximum number of pages to scrape
            email: LinkedIn email for login
            password: LinkedIn password for login
            
        Returns:
            List of job data as lists
        """
        driver = self._setup_driver()
        jobs_data = []
        
        try:
            # Log in to LinkedIn
            if email and password:
                self._login(driver, email, password)
            
            # Navigate to LinkedIn jobs search
            search_url = f"https://www.linkedin.com/jobs/search/?keywords={job_title.replace(' ', '%20')}&location={location.replace(' ', '%20')}"
            driver.get(search_url)
            time.sleep(4)
            
            for page in range(max_pages):
                print(f"Scraping page {page + 1}...")
                
                # Wait for job listings to load
                WebDriverWait(driver, 20).until(
                    EC.presence_of_element_located((By.XPATH, "//ul[contains(@class, 'jobs-search-results__list')]"))
                )
                
                # Get all job elements on current page
                job_elements = driver.find_elements(By.XPATH, "//li[contains(@class, 'jobs-search-results__list-item')]")
                
                for i, job_element in enumerate(job_elements):
                    try:
                        print(f"Processing job {i + 1} on page {page + 1}...")
                        
                        # Extract job details
                        job_data = self._extract_job_details(driver, job_element)
                        
                        if job_data:
                            # Convert to list format for CSV compatibility
                            job_list = [
                                job_data["job_title"],
                                job_data["job_description"],
                                job_data["job_location"],
                                job_data["job_skills"],
                                job_data["job_experience"],
                                job_data["job_salary"],
                                job_data["job_company"],
                                job_data["job_website"],
                                job_data["job_url"],
                                job_data["job_posted_date"],
                                job_data["job_posted_by"],
                                job_data["job_posted_by_url"]
                            ]
                            jobs_data.append(job_list)
                        
                        # Random delay to avoid detection
                        time.sleep(random.uniform(1, 3))
                        
                    except Exception as e:
                        print(f"Error processing job {i + 1}: {e}")
                        continue
                
                # Try to go to next page
                try:
                    next_button = driver.find_element(By.XPATH, "//button[@aria-label='Next']")
                    if next_button.is_enabled():
                        next_button.click()
                        time.sleep(3)
                    else:
                        print("No more pages available")
                        break
                except NoSuchElementException:
                    print("No more pages available")
                    break
                
                # Random delay between pages
                time.sleep(random.uniform(2, 5))
                
        except Exception as e:
            print(f"Error during scraping: {e}")
        finally:
            driver.quit()
        
        print(f"Scraped {len(jobs_data)} jobs successfully")
        return jobs_data
    
    def save_to_csv(self, data: List[List], filename: str = "linkedin_jobs.csv"):
        """Save the scraped job data to a CSV file."""
        if os.path.isabs(filename):
            path = filename
        elif os.path.dirname(filename):
            path = filename
            os.makedirs(os.path.dirname(path), exist_ok=True)
        else:
            path = os.path.join(self.output_dir, filename)
        
        headers = [
            "job_title", "job_description", "job_location", "job_skills",
            "job_experience", "job_salary", "job_company", "job_website", "job_url",
            "job_posted_date", "job_posted_by", "job_posted_by_url"
        ]
        
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(data)
        
        print(f"Saved {len(data)} jobs to {path}")


# Example usage
if __name__ == "__main__":
    scraper = LinkedInJobScraper()
    
    # Scrape jobs for "Senior Data Engineer" in "Germany"
    jobs = scraper.scrape_linkedin_jobs(
        job_title="Senior Data Engineer",
        location="Germany",
        max_pages=2
    )
    
    # Save to CSV
    scraper.save_to_csv(jobs, "data/senior_data_engineer_germany.csv")
