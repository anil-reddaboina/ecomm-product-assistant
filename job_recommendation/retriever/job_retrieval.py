import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(project_root))

from typing import List
from langchain_core.documents import Document
from langchain_astradb import AstraDBVectorStore
from langchain.retrievers import ContextualCompressionRetriever
from langchain.retrievers.document_compressors import LLMChainExtractor
from langchain.retrievers.multi_query import MultiQueryRetriever
from langchain_core.prompts import PromptTemplate

# Import from existing product_assistant modules
from product_assistant.utils.model_loader import ModelLoader
from product_assistant.utils.config_loader import load_config

class JobRetriever:
    """
    Job-specific retrieval system that extends the existing retriever patterns.
    """

    def __init__(self):
        """
        Initialize the job retriever with configuration and models.
        """
        print("Initializing JobRetriever...")
        self.model_loader = ModelLoader()
        self.config = load_config()
        self.embedding_model = self.model_loader.load_embeddings()
        self.llm = self.model_loader.load_llm()
        self._setup_vector_store()

    def _setup_vector_store(self):
        """
        Setup AstraDB vector store for job data.
        """
        import os
        from dotenv import load_dotenv
        
        load_dotenv()
        
        collection_name = self.config["job_recommendation"]["astra_db"]["collection_name"]
        
        self.vstore = AstraDBVectorStore(
            embedding=self.embedding_model,
            collection_name=collection_name,
            api_endpoint=os.getenv("ASTRA_DB_API_ENDPOINT"),
            token=os.getenv("ASTRA_DB_APPLICATION_TOKEN"),
            namespace=os.getenv("ASTRA_DB_KEYSPACE"),
        )

    def load_retriever(self):
        """
        Load and configure the job retriever with contextual compression.
        """
        # Base retriever
        base_retriever = self.vstore.as_retriever(
            search_kwargs={
                "k": self.config["job_recommendation"]["retriever"]["top_k"]
            }
        )

        # Multi-query retriever for better results
        multi_query_retriever = MultiQueryRetriever.from_llm(
            retriever=base_retriever,
            llm=self.llm,
            prompt=PromptTemplate(
                input_variables=["question"],
                template="""You are an AI language model assistant. Your task is to generate five 
                different versions of the given user question to retrieve relevant documents from a vector 
                database. By generating multiple perspectives on the user question, your goal is to help 
                the user overcome some of the limitations of the distance-based similarity search. 
                Generate these alternative questions rephrasing the original question about job postings, 
                skills, and career information.

                Original question: {question}

                Generate 5 alternative questions:"""
            )
        )

        # Contextual compression retriever
        compressor = LLMChainExtractor.from_llm(self.llm)
        compression_retriever = ContextualCompressionRetriever(
            base_compressor=compressor,
            base_retriever=multi_query_retriever
        )

        return compression_retriever

    def search_jobs(self, query: str, filters: dict = None) -> List[Document]:
        """
        Search for jobs based on query and optional filters.
        
        Args:
            query: Search query
            filters: Optional filters (job_title, location, company, etc.)
            
        Returns:
            List of relevant job documents
        """
        retriever = self.load_retriever()
        documents = retriever.invoke(query)
        
        # Apply filters if provided
        if filters:
            filtered_docs = []
            for doc in documents:
                metadata = doc.metadata
                match = True
                
                for key, value in filters.items():
                    if key in metadata:
                        if isinstance(value, str):
                            if value.lower() not in metadata[key].lower():
                                match = False
                                break
                        else:
                            if metadata[key] != value:
                                match = False
                                break
                
                if match:
                    filtered_docs.append(doc)
            
            return filtered_docs
        
        return documents

    def get_skills_analysis(self, job_title: str, location: str = None) -> dict:
        """
        Analyze skills for a specific job title and location.
        
        Args:
            job_title: Job title to analyze
            location: Optional location filter
            
        Returns:
            Dictionary with skills analysis
        """
        # Search for jobs with the given title
        query = f"skills requirements for {job_title}"
        filters = {"job_title": job_title} if job_title else {}
        
        if location:
            filters["job_location"] = location
        
        documents = self.search_jobs(query, filters)
        
        # Extract and count skills
        skill_counts = {}
        total_jobs = len(documents)
        
        for doc in documents:
            skills = doc.metadata.get("job_skills", "")
            if skills and skills != "N/A":
                skill_list = [skill.strip() for skill in skills.split(",")]
                for skill in skill_list:
                    if skill:  # Skip empty skills
                        skill_counts[skill] = skill_counts.get(skill, 0) + 1
        
        # Sort by frequency
        top_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)
        
        return {
            "job_title": job_title,
            "location": location,
            "total_jobs": total_jobs,
            "top_skills": top_skills[:5],  # Top 5 skills
            "all_skills": skill_counts
        }

    def get_job_market_insights(self, job_title: str, location: str = None) -> dict:
        """
        Get comprehensive job market insights.
        
        Args:
            job_title: Job title to analyze
            location: Optional location filter
            
        Returns:
            Dictionary with market insights
        """
        query = f"job market analysis for {job_title}"
        filters = {"job_title": job_title} if job_title else {}
        
        if location:
            filters["job_location"] = location
        
        documents = self.search_jobs(query, filters)
        
        # Analyze salary information
        salaries = []
        companies = set()
        locations = set()
        
        for doc in documents:
            salary = doc.metadata.get("job_salary", "")
            if salary and salary != "N/A":
                salaries.append(salary)
            
            company = doc.metadata.get("job_company", "")
            if company and company != "N/A":
                companies.add(company)
            
            job_location = doc.metadata.get("job_location", "")
            if job_location and job_location != "N/A":
                locations.add(job_location)
        
        return {
            "job_title": job_title,
            "location": location,
            "total_jobs": len(documents),
            "companies": list(companies),
            "locations": list(locations),
            "salary_info": salaries,
            "market_demand": len(documents)  # Simple demand indicator
        }

    def format_job_results(self, documents: List[Document]) -> str:
        """
        Format job search results for display.
        
        Args:
            documents: List of job documents
            
        Returns:
            Formatted string with job information
        """
        if not documents:
            return "No relevant job postings found."
        
        formatted_results = []
        for i, doc in enumerate(documents, 1):
            metadata = doc.metadata
            formatted_job = f"""
Job #{i}:
Title: {metadata.get('job_title', 'N/A')}
Company: {metadata.get('job_company', 'N/A')}
Location: {metadata.get('job_location', 'N/A')}
Skills: {metadata.get('job_skills', 'N/A')}
Salary: {metadata.get('job_salary', 'N/A')}
Posted Date: {metadata.get('job_posted_date', 'N/A')}
URL: {metadata.get('job_url', 'N/A')}
Description: {doc.page_content[:200]}...
"""
            formatted_results.append(formatted_job)
        
        return "\n".join(formatted_results)


# Example usage
if __name__ == "__main__":
    retriever = JobRetriever()
    
    # Search for jobs
    jobs = retriever.search_jobs("Senior Data Engineer", {"job_location": "Germany"})
    print(f"Found {len(jobs)} jobs")
    
    # Get skills analysis
    skills_analysis = retriever.get_skills_analysis("Senior Data Engineer", "Germany")
    print("\nSkills Analysis:")
    print(f"Job Title: {skills_analysis['job_title']}")
    print(f"Location: {skills_analysis['location']}")
    print(f"Total Jobs: {skills_analysis['total_jobs']}")
    print("Top 5 Skills:")
    for skill, count in skills_analysis['top_skills']:
        print(f"  {skill}: {count} occurrences")
    
    # Get market insights
    market_insights = retriever.get_job_market_insights("Senior Data Engineer", "Germany")
    print(f"\nMarket Insights:")
    print(f"Total Jobs: {market_insights['total_jobs']}")
    print(f"Companies: {len(market_insights['companies'])}")
    print(f"Locations: {len(market_insights['locations'])}")
