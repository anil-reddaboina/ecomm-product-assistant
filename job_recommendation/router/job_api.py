import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(project_root))

from fastapi import APIRouter, HTTPException, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from typing import Optional, Dict, Any
import os
from dotenv import load_dotenv

# Import job-specific modules
from job_recommendation.etl.linkedin_scraper import LinkedInJobScraper
from job_recommendation.etl.job_data_ingestion import JobDataIngestion
from job_recommendation.workflow.job_rag_workflow import JobAgenticRAG
from job_recommendation.retriever.job_retrieval import JobRetriever

# Load environment variables
load_dotenv()

# Create router
router = APIRouter(prefix="/jobs", tags=["jobs"])

# Setup templates
templates = Jinja2Templates(directory="templates")

# Initialize components
job_rag = JobAgenticRAG()
job_retriever = JobRetriever()

@router.get("/", response_class=HTMLResponse)
async def job_home(request: Request):
    """Job recommendation system home page."""
    return templates.TemplateResponse("job_chat.html", {"request": request})

@router.post("/scrape", response_class=JSONResponse)
async def scrape_linkedin_jobs(
    job_title: str = Form(...),
    location: str = Form(...),
    max_pages: int = Form(2)
):
    """
    Scrape LinkedIn jobs for a given job title and location.
    
    Args:
        job_title: Job title to search for
        location: Location to search in
        max_pages: Maximum number of pages to scrape
        
    Returns:
        JSON response with scraping results
    """
    try:
        print(f"Starting LinkedIn job scraping for '{job_title}' in '{location}'")
        
        # Initialize scraper
        scraper = LinkedInJobScraper()
        
        # Scrape jobs
        jobs_data = scraper.scrape_linkedin_jobs(
            job_title=job_title,
            location=location,
            max_pages=max_pages
        )
        
        if not jobs_data:
            return JSONResponse(
                content={
                    "success": False,
                    "message": "No jobs found. Please try different search terms.",
                    "jobs_count": 0
                },
                status_code=404
            )
        
        # Save to CSV
        filename = f"linkedin_jobs_{job_title.replace(' ', '_')}_{location.replace(' ', '_')}.csv"
        scraper.save_to_csv(jobs_data, f"data/{filename}")
        
        return JSONResponse(
            content={
                "success": True,
                "message": f"Successfully scraped {len(jobs_data)} jobs",
                "jobs_count": len(jobs_data),
                "filename": filename,
                "sample_jobs": jobs_data[:3]  # Return first 3 jobs as sample
            }
        )
        
    except Exception as e:
        print(f"Error during job scraping: {e}")
        return JSONResponse(
            content={
                "success": False,
                "message": f"Error during scraping: {str(e)}",
                "jobs_count": 0
            },
            status_code=500
        )

@router.post("/ingest", response_class=JSONResponse)
async def ingest_job_data():
    """
    Ingest scraped job data into AstraDB vector store.
    
    Returns:
        JSON response with ingestion results
    """
    try:
        print("Starting job data ingestion...")
        
        # Initialize ingestion
        ingestion = JobDataIngestion()
        
        # Run ingestion pipeline
        ingestion.run_pipeline()
        
        return JSONResponse(
            content={
                "success": True,
                "message": "Job data successfully ingested into AstraDB"
            }
        )
        
    except Exception as e:
        print(f"Error during data ingestion: {e}")
        return JSONResponse(
            content={
                "success": False,
                "message": f"Error during ingestion: {str(e)}"
            },
            status_code=500
        )

@router.post("/query", response_class=HTMLResponse)
async def query_jobs(msg: str = Form(...)):
    """
    Query the job recommendation system.
    
    Args:
        msg: User query about jobs, skills, or career advice
        
    Returns:
        HTML response with job recommendations
    """
    try:
        print(f"Processing job query: {msg}")
        
        # Process query through job RAG workflow
        response = job_rag.run(msg)
        
        return response
        
    except Exception as e:
        print(f"Error processing job query: {e}")
        return f"Error processing your query: {str(e)}"

@router.get("/skills/{job_title}", response_class=JSONResponse)
async def get_skills_analysis(
    job_title: str,
    location: Optional[str] = None
):
    """
    Get skills analysis for a specific job title and location.
    
    Args:
        job_title: Job title to analyze
        location: Optional location filter
        
    Returns:
        JSON response with skills analysis
    """
    try:
        print(f"Getting skills analysis for '{job_title}' in '{location}'")
        
        # Get skills analysis
        skills_analysis = job_retriever.get_skills_analysis(job_title, location)
        
        return JSONResponse(
            content={
                "success": True,
                "job_title": job_title,
                "location": location,
                "analysis": skills_analysis
            }
        )
        
    except Exception as e:
        print(f"Error getting skills analysis: {e}")
        return JSONResponse(
            content={
                "success": False,
                "message": f"Error getting skills analysis: {str(e)}"
            },
            status_code=500
        )

@router.get("/market/{job_title}", response_class=JSONResponse)
async def get_market_insights(
    job_title: str,
    location: Optional[str] = None
):
    """
    Get market insights for a specific job title and location.
    
    Args:
        job_title: Job title to analyze
        location: Optional location filter
        
    Returns:
        JSON response with market insights
    """
    try:
        print(f"Getting market insights for '{job_title}' in '{location}'")
        
        # Get market insights
        market_insights = job_retriever.get_job_market_insights(job_title, location)
        
        return JSONResponse(
            content={
                "success": True,
                "job_title": job_title,
                "location": location,
                "insights": market_insights
            }
        )
        
    except Exception as e:
        print(f"Error getting market insights: {e}")
        return JSONResponse(
            content={
                "success": False,
                "message": f"Error getting market insights: {str(e)}"
            },
            status_code=500
        )

@router.get("/search", response_class=JSONResponse)
async def search_jobs(
    query: str,
    job_title: Optional[str] = None,
    location: Optional[str] = None,
    company: Optional[str] = None
):
    """
    Search for jobs based on query and filters.
    
    Args:
        query: Search query
        job_title: Optional job title filter
        location: Optional location filter
        company: Optional company filter
        
    Returns:
        JSON response with job search results
    """
    try:
        print(f"Searching jobs with query: {query}")
        
        # Build filters
        filters = {}
        if job_title:
            filters["job_title"] = job_title
        if location:
            filters["job_location"] = location
        if company:
            filters["job_company"] = company
        
        # Search jobs
        jobs = job_retriever.search_jobs(query, filters)
        
        # Format results
        formatted_jobs = []
        for job in jobs:
            formatted_jobs.append({
                "title": job.metadata.get("job_title", "N/A"),
                "company": job.metadata.get("job_company", "N/A"),
                "location": job.metadata.get("job_location", "N/A"),
                "skills": job.metadata.get("job_skills", "N/A"),
                "salary": job.metadata.get("job_salary", "N/A"),
                "url": job.metadata.get("job_url", "N/A"),
                "posted_date": job.metadata.get("job_posted_date", "N/A"),
                "description": job.page_content[:200] + "..."
            })
        
        return JSONResponse(
            content={
                "success": True,
                "query": query,
                "filters": filters,
                "jobs_count": len(formatted_jobs),
                "jobs": formatted_jobs
            }
        )
        
    except Exception as e:
        print(f"Error searching jobs: {e}")
        return JSONResponse(
            content={
                "success": False,
                "message": f"Error searching jobs: {str(e)}"
            },
            status_code=500
        )

@router.get("/health", response_class=JSONResponse)
async def health_check():
    """Health check endpoint for the job recommendation system."""
    try:
        # Check if components are initialized
        components_status = {
            "job_rag": job_rag is not None,
            "job_retriever": job_retriever is not None,
            "environment_variables": all([
                os.getenv("GOOGLE_API_KEY"),
                os.getenv("ASTRA_DB_API_ENDPOINT"),
                os.getenv("ASTRA_DB_APPLICATION_TOKEN"),
                os.getenv("ASTRA_DB_KEYSPACE")
            ])
        }
        
        all_healthy = all(components_status.values())
        
        return JSONResponse(
            content={
                "status": "healthy" if all_healthy else "unhealthy",
                "components": components_status,
                "timestamp": str(datetime.now())
            },
            status_code=200 if all_healthy else 503
        )
        
    except Exception as e:
        return JSONResponse(
            content={
                "status": "unhealthy",
                "error": str(e),
                "timestamp": str(datetime.now())
            },
            status_code=503
        )

# Import datetime for health check
from datetime import datetime
