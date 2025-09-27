import sys
from pathlib import Path

# Add the project root to the Python path for direct script execution
project_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(project_root))

import os
import pandas as pd
from dotenv import load_dotenv
from typing import List
from langchain_core.documents import Document
from langchain_astradb import AstraDBVectorStore

# Import from existing product_assistant modules
from product_assistant.utils.model_loader import ModelLoader
from product_assistant.utils.config_loader import load_config

class JobDataIngestion:
    """
    Class to handle job data transformation and ingestion into AstraDB vector store.
    Follows the same patterns as the existing DataIngestion class.
    """

    def __init__(self):
        """
        Initialize environment variables, embedding model, and set CSV file path.
        """
        print("Initializing JobDataIngestion pipeline...")
        self.model_loader = ModelLoader()
        self._load_env_variables()
        self.csv_path = self._get_csv_path()
        self.job_data = self._load_csv()
        self.config = load_config()

    def _load_env_variables(self):
        """
        Load and validate required environment variables.
        """
        load_dotenv()
        
        required_vars = ["GOOGLE_API_KEY", "ASTRA_DB_API_ENDPOINT", "ASTRA_DB_APPLICATION_TOKEN", "ASTRA_DB_KEYSPACE"]
        
        missing_vars = [var for var in required_vars if os.getenv(var) is None]
        if missing_vars:
            raise EnvironmentError(f"Missing environment variables: {missing_vars}")
        
        self.google_api_key = os.getenv("GOOGLE_API_KEY")
        self.db_api_endpoint = os.getenv("ASTRA_DB_API_ENDPOINT")
        self.db_application_token = os.getenv("ASTRA_DB_APPLICATION_TOKEN")
        self.db_keyspace = os.getenv("ASTRA_DB_KEYSPACE")

    def _get_csv_path(self):
        """
        Get path to the CSV file located inside 'data' folder.
        """
        current_dir = os.getcwd()
        csv_path = os.path.join(current_dir, 'data', 'linkedin_jobs.csv')

        if not os.path.exists(csv_path):
            raise FileNotFoundError(f"CSV file not found at: {csv_path}")

        return csv_path

    def _load_csv(self):
        """
        Load job data from CSV.
        """
        df = pd.read_csv(self.csv_path)
        expected_columns = {
            'job_title', 'job_description', 'job_location', 'job_skills',
            'job_salary', 'job_company', 'job_website', 'job_url',
            'job_posted_date', 'job_posted_by', 'job_posted_by_url'
        }

        if not expected_columns.issubset(set(df.columns)):
            raise ValueError(f"CSV must contain columns: {expected_columns}")

        return df

    def transform_data(self):
        """
        Transform job data into list of LangChain Document objects.
        """
        job_list = []

        for _, row in self.job_data.iterrows():
            job_entry = {
                "job_title": row["job_title"],
                "job_description": row["job_description"],
                "job_location": row["job_location"],
                "job_skills": row["job_skills"],
                "job_salary": row["job_salary"],
                "job_company": row["job_company"],
                "job_website": row["job_website"],
                "job_url": row["job_url"],
                "job_posted_date": row["job_posted_date"],
                "job_posted_by": row["job_posted_by"],
                "job_posted_by_url": row["job_posted_by_url"]
            }
            job_list.append(job_entry)

        documents = []
        for entry in job_list:
            # Create comprehensive content for embedding
            content = f"""
            Job Title: {entry["job_title"]}
            Company: {entry["job_company"]}
            Location: {entry["job_location"]}
            Skills: {entry["job_skills"]}
            Salary: {entry["job_salary"]}
            Description: {entry["job_description"]}
            Posted Date: {entry["job_posted_date"]}
            Posted By: {entry["job_posted_by"]}
            """
            
            metadata = {
                "job_title": entry["job_title"],
                "job_company": entry["job_company"],
                "job_location": entry["job_location"],
                "job_skills": entry["job_skills"],
                "job_salary": entry["job_salary"],
                "job_website": entry["job_website"],
                "job_url": entry["job_url"],
                "job_posted_date": entry["job_posted_date"],
                "job_posted_by": entry["job_posted_by"],
                "job_posted_by_url": entry["job_posted_by_url"]
            }
            
            doc = Document(page_content=content.strip(), metadata=metadata)
            documents.append(doc)

        print(f"Transformed {len(documents)} job documents.")
        return documents

    def store_in_vector_db(self, documents: List[Document]):
        """
        Store documents into AstraDB vector store.
        """
        collection_name = self.config["job_recommendation"]["astra_db"]["collection_name"]
        vstore = AstraDBVectorStore(
            embedding=self.model_loader.load_embeddings(),
            collection_name=collection_name,
            api_endpoint=self.db_api_endpoint,
            token=self.db_application_token,
            namespace=self.db_keyspace,
        )

        inserted_ids = vstore.add_documents(documents)
        print(f"Successfully inserted {len(inserted_ids)} job documents into AstraDB.")
        return vstore, inserted_ids

    def run_pipeline(self):
        """
        Run the full data ingestion pipeline: transform data and store into vector DB.
        """
        documents = self.transform_data()
        vstore, _ = self.store_in_vector_db(documents)

        # Optionally do a quick search
        query = "What are the top skills for Senior Data Engineer jobs?"
        results = vstore.similarity_search(query)

        print(f"\nSample search results for query: '{query}'")
        for res in results:
            print(f"Content: {res.page_content[:200]}...")
            print(f"Metadata: {res.metadata}\n")

    def analyze_skills(self, job_title: str, location: str) -> dict:
        """
        Analyze skills from job postings for a specific job title and location.
        """
        documents = self.transform_data()
        
        # Filter documents by job title and location
        filtered_docs = []
        for doc in documents:
            metadata = doc.metadata
            if (job_title.lower() in metadata.get("job_title", "").lower() and
                location.lower() in metadata.get("job_location", "").lower()):
                filtered_docs.append(doc)
        
        # Extract and count skills
        skill_counts = {}
        for doc in filtered_docs:
            skills = doc.metadata.get("job_skills", "")
            if skills and skills != "N/A":
                skill_list = [skill.strip() for skill in skills.split(",")]
                for skill in skill_list:
                    skill_counts[skill] = skill_counts.get(skill, 0) + 1
        
        # Sort by frequency and return top skills
        top_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)
        
        return {
            "job_title": job_title,
            "location": location,
            "total_jobs": len(filtered_docs),
            "top_skills": top_skills[:5],  # Top 5 skills
            "all_skills": skill_counts
        }


# Run if this file is executed directly
if __name__ == "__main__":
    ingestion = JobDataIngestion()
    ingestion.run_pipeline()
    
    # Example skills analysis
    skills_analysis = ingestion.analyze_skills("Senior Data Engineer", "Germany")
    print("\nSkills Analysis:")
    print(f"Job Title: {skills_analysis['job_title']}")
    print(f"Location: {skills_analysis['location']}")
    print(f"Total Jobs: {skills_analysis['total_jobs']}")
    print("Top 5 Skills:")
    for skill, count in skills_analysis['top_skills']:
        print(f"  {skill}: {count} occurrences")
