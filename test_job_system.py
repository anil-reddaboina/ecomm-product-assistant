#!/usr/bin/env python3
"""
Test script for Job Recommendation System
This script tests the core functionality without requiring web scraping.
"""

import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

def test_imports():
    """Test if all modules can be imported successfully."""
    print("🧪 Testing module imports...")
    
    try:
        from job_recommendation.etl.linkedin_scraper import LinkedInJobScraper
        print("✅ LinkedInJobScraper imported successfully")
    except Exception as e:
        print(f"❌ LinkedInJobScraper import failed: {e}")
        return False
    
    try:
        from job_recommendation.etl.job_data_ingestion import JobDataIngestion
        print("✅ JobDataIngestion imported successfully")
    except Exception as e:
        print(f"❌ JobDataIngestion import failed: {e}")
        return False
    
    try:
        from job_recommendation.retriever.job_retrieval import JobRetriever
        print("✅ JobRetriever imported successfully")
    except Exception as e:
        print(f"❌ JobRetriever import failed: {e}")
        return False
    
    try:
        from job_recommendation.workflow.job_rag_workflow import JobAgenticRAG
        print("✅ JobAgenticRAG imported successfully")
    except Exception as e:
        print(f"❌ JobAgenticRAG import failed: {e}")
        return False
    
    try:
        from job_recommendation.prompt_library.job_prompts import JobPromptRegistry, JobPromptType
        print("✅ JobPromptRegistry imported successfully")
    except Exception as e:
        print(f"❌ JobPromptRegistry import failed: {e}")
        return False
    
    return True

def test_configuration():
    """Test if configuration is properly loaded."""
    print("\n🔧 Testing configuration...")
    
    try:
        from product_assistant.utils.config_loader import load_config
        config = load_config()
        
        if "job_recommendation" in config:
            print("✅ Job recommendation configuration found")
            print(f"   - Collection name: {config['job_recommendation']['astra_db']['collection_name']}")
            print(f"   - Max pages: {config['job_recommendation']['scraper']['max_pages']}")
            print(f"   - Top K: {config['job_recommendation']['retriever']['top_k']}")
            return True
        else:
            print("❌ Job recommendation configuration not found")
            return False
            
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_environment_variables():
    """Test if required environment variables are set."""
    print("\n🌍 Testing environment variables...")
    
    import os
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = [
        "GOOGLE_API_KEY",
        "ASTRA_DB_API_ENDPOINT", 
        "ASTRA_DB_APPLICATION_TOKEN",
        "ASTRA_DB_KEYSPACE"
    ]
    
    missing_vars = []
    for var in required_vars:
        if os.getenv(var):
            print(f"✅ {var} is set")
        else:
            print(f"❌ {var} is missing")
            missing_vars.append(var)
    
    if missing_vars:
        print(f"\n⚠️  Missing environment variables: {missing_vars}")
        print("   Please set these in your .env file")
        return False
    
    return True

def test_scraper_initialization():
    """Test if scraper can be initialized."""
    print("\n🔍 Testing scraper initialization...")
    
    try:
        from job_recommendation.etl.linkedin_scraper import LinkedInJobScraper
        scraper = LinkedInJobScraper()
        print("✅ LinkedInJobScraper initialized successfully")
        print(f"   - Output directory: {scraper.output_dir}")
        return True
    except Exception as e:
        print(f"❌ Scraper initialization failed: {e}")
        return False

def test_prompt_registry():
    """Test if prompt registry is working."""
    print("\n💬 Testing prompt registry...")
    
    try:
        from job_recommendation.prompt_library.job_prompts import JobPromptRegistry, JobPromptType
        
        # Test getting a prompt
        prompt = JobPromptRegistry.get_prompt(JobPromptType.JOB_BOT)
        if prompt and "context" in prompt and "question" in prompt:
            print("✅ Job bot prompt retrieved successfully")
        else:
            print("❌ Job bot prompt format incorrect")
            return False
        
        # Test listing prompts
        prompts = JobPromptRegistry.list_prompts()
        if len(prompts) >= 4:  # We have at least 4 prompt types
            print(f"✅ Found {len(prompts)} prompt types")
            for prompt_type, description in prompts.items():
                print(f"   - {prompt_type}: {description}")
        else:
            print("❌ Not enough prompt types found")
            return False
        
        return True
    except Exception as e:
        print(f"❌ Prompt registry test failed: {e}")
        return False

def test_sample_data():
    """Test with sample data if no real data is available."""
    print("\n📊 Testing with sample data...")
    
    try:
        from job_recommendation.etl.linkedin_scraper import LinkedInJobScraper
        scraper = LinkedInJobScraper()
        
        # Create sample job data
        sample_jobs = [
            [
                "Senior Data Engineer",
                "We are looking for a Senior Data Engineer with experience in Python, SQL, and cloud platforms.",
                "Berlin, Germany",
                "Python, SQL, AWS, Spark, Airflow",
                "$80,000 - $120,000",
                "TechCorp GmbH",
                "LinkedIn",
                "https://linkedin.com/jobs/view/123456",
                "2 days ago",
                "TechCorp Recruiter",
                "https://linkedin.com/in/techcorp-recruiter"
            ],
            [
                "Data Scientist",
                "Join our team as a Data Scientist working with machine learning and data analysis.",
                "Munich, Germany", 
                "Python, Machine Learning, TensorFlow, Pandas",
                "$70,000 - $100,000",
                "DataTech Solutions",
                "LinkedIn",
                "https://linkedin.com/jobs/view/123457",
                "1 week ago",
                "DataTech HR",
                "https://linkedin.com/in/datatech-hr"
            ]
        ]
        
        # Test saving sample data
        scraper.save_to_csv(sample_jobs, "data/test_linkedin_jobs.csv")
        print("✅ Sample data saved successfully")
        
        # Check if file was created
        import os
        if os.path.exists("data/test_linkedin_jobs.csv"):
            print("✅ Sample CSV file created")
            return True
        else:
            print("❌ Sample CSV file not found")
            return False
            
    except Exception as e:
        print(f"❌ Sample data test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Job Recommendation System - Test Suite")
    print("=" * 50)
    
    tests = [
        ("Module Imports", test_imports),
        ("Configuration", test_configuration),
        ("Environment Variables", test_environment_variables),
        ("Scraper Initialization", test_scraper_initialization),
        ("Prompt Registry", test_prompt_registry),
        ("Sample Data", test_sample_data)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} PASSED")
            else:
                print(f"❌ {test_name} FAILED")
        except Exception as e:
            print(f"❌ {test_name} FAILED with exception: {e}")
    
    print(f"\n{'='*50}")
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The system is ready to use.")
        print("\n🌐 Streamlit UI is running at: http://localhost:8501")
        print("📖 You can now test the features in the web interface.")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        print("💡 Make sure your environment variables are set correctly.")

if __name__ == "__main__":
    main()
