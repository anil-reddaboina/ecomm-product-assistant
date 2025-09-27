# 🛒 Job Recommendation System

A sophisticated **AI-powered LinkedIn job scraping and recommendation system** that extends the existing e-commerce product assistant architecture. This system provides intelligent job market analysis, skills extraction, and career guidance using advanced RAG (Retrieval-Augmented Generation) techniques.

## 🏗️ Architecture Overview

The Job Recommendation System builds upon the existing e-commerce product assistant to provide comprehensive job market intelligence:

- **LinkedIn Job Scraping**: Automated extraction of job postings with comprehensive metadata
- **Vector Database Storage**: Intelligent storage and retrieval using AstraDB
- **Skills Analysis**: AI-powered extraction and analysis of required technical skills
- **Market Insights**: Real-time job market analysis and trends
- **Agentic RAG**: Intelligent query processing using LangGraph workflows

### Core Technologies Stack

- **LLM Framework**: LangChain 0.3.27 + LangGraph 0.6.7
- **Vector Database**: AstraDB (DataStax) - Collection: "linkedin_jobs"
- **Embeddings**: Google Generative AI (text-embedding-004)
- **LLM Providers**: Google Gemini 2.0 Flash + Groq DeepSeek
- **Web Scraping**: Selenium + BeautifulSoup + Undetected ChromeDriver
- **Web Framework**: FastAPI + Streamlit
- **Evaluation**: RAGAS metrics

## 🔄 Data Flow Architecture

### 1. Data Collection Phase
- **Input**: Job title, Location
- **Process**: 
  - Scrape LinkedIn job postings using Selenium with anti-detection measures
  - Extract comprehensive job details (title, description, skills, salary, company, etc.)
  - Parse HTML using BeautifulSoup
  - Store raw data in CSV format

### 2. Data Processing Phase
- **Input**: Raw CSV data
- **Process**:
  - Transform data into LangChain Documents
  - Generate embeddings using Google text-embedding-004
  - Store in AstraDB vector database (collection: "linkedin_jobs")
  - Preserve metadata for job details

### 3. Query Processing Phase
- **Input**: User query (e.g., "What are the top skills for Senior Data Engineer in Germany?")
- **Process**:
  - Route through Agentic RAG workflow
  - Retrieve relevant job postings
  - Analyze and extract skills
  - Generate structured response

### 4. Response Generation Phase
- **Output Formats**:
  - Job listings table with all required fields
  - Top 5 technical skills analysis
  - Market insights and trends
  - Salary information

## 📁 Module Structure

```
job_recommendation/
├── __init__.py
├── etl/
│   ├── __init__.py
│   ├── linkedin_scraper.py      # LinkedIn job scraping
│   └── job_data_ingestion.py   # Data transformation & storage
├── retriever/
│   ├── __init__.py
│   └── job_retrieval.py        # Job-specific retrieval logic
├── workflow/
│   ├── __init__.py
│   └── job_rag_workflow.py     # Job-specific RAG workflow
├── router/
│   ├── __init__.py
│   └── job_api.py             # Job-specific API endpoints
├── prompt_library/
│   ├── __init__.py
│   └── job_prompts.py         # Job-specific prompts
├── utils/
│   ├── __init__.py
│   └── job_utils.py           # Job-specific utilities
└── evaluation/
    ├── __init__.py
    └── job_evaluation.py      # Job-specific evaluation metrics
```

## 🎯 Key Features

### Intelligent LinkedIn Job Scraping
- Automated LinkedIn job data extraction using undetected-chromedriver
- Handles anti-bot detection and rate limiting
- Extracts comprehensive job metadata:
  - Job title, description, location
  - Required skills and technologies
  - Salary information
  - Company details and URLs
  - Posted date and recruiter information

### Advanced RAG Pipeline
- **Multi-step Agentic Workflow**:
  - Assistant → Retriever → Grader → Generator/Rewriter
  - Context-aware decision making
  - Automatic query refinement
  - Document relevance scoring
- **Query Classification**: Automatically determines query type (skills analysis, market insights, job search, career advice)

### Vector Database Integration
- **AstraDB Vector Store**: Scalable, managed vector database
- **Embedding Management**: Google's latest embedding models
- **Metadata Preservation**: Rich job information storage
- **Similarity Search**: Semantic job matching

### Skills Analysis & Market Insights
- **Automated Skills Extraction**: AI-powered technical skills identification
- **Market Analysis**: Real-time job market trends and insights
- **Salary Information**: Compensation analysis and trends
- **Company Insights**: Top employers and hiring patterns

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Chrome browser (for web scraping)
- AstraDB account (for vector storage)
- Google API key (for embeddings)
- Groq API key (for LLM)

### Environment Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Configuration**
   Update your `.env` file with the following variables:
   ```env
   # Existing variables (reused)
   GOOGLE_API_KEY=your_google_api_key
   GROQ_API_KEY=your_groq_api_key
   ASTRA_DB_API_ENDPOINT=your_astradb_endpoint
   ASTRA_DB_APPLICATION_TOKEN=your_astradb_token
   ASTRA_DB_KEYSPACE=your_keyspace
   
   # Optional for authenticated LinkedIn scraping
   LINKEDIN_USERNAME=your_linkedin_username
   LINKEDIN_PASSWORD=your_linkedin_password
   ```

### Running the Application

1. **Streamlit UI for Job Scraping**
   ```bash
   streamlit run job_scraper_ui.py
   ```

2. **FastAPI Server with Job Endpoints**
   ```bash
   uvicorn product_assistant.router.main:app --reload
   ```

3. **Direct Job Scraping**
   ```python
   from job_recommendation.etl.linkedin_scraper import LinkedInJobScraper
   
   scraper = LinkedInJobScraper()
   jobs = scraper.scrape_linkedin_jobs("Senior Data Engineer", "Germany", max_pages=2)
   scraper.save_to_csv(jobs, "data/senior_data_engineer_germany.csv")
   ```

4. **Data Ingestion**
   ```python
   from job_recommendation.etl.job_data_ingestion import JobDataIngestion
   
   ingestion = JobDataIngestion()
   ingestion.run_pipeline()
   ```

## 🔧 Configuration

The system uses YAML-based configuration (`config/config.yaml`):

```yaml
# Job Recommendation System Configuration
job_recommendation:
  astra_db:
    collection_name: "linkedin_jobs"
  scraper:
    max_pages: 5
    delay_between_requests: 2
    headless_mode: true
    max_jobs_per_page: 25
  retriever:
    top_k: 15
    score_threshold: 0.7
  skills_analysis:
    top_skills_count: 5
    min_skill_frequency: 2
```

## 📊 Use Cases

1. **Job Market Analysis**: Comprehensive analysis of job postings for specific roles and locations
2. **Skills Gap Analysis**: Identify required skills for career transitions
3. **Salary Research**: Market-based salary insights and trends
4. **Company Intelligence**: Top employers and hiring patterns
5. **Career Guidance**: AI-powered career advice and recommendations

## 🌐 API Endpoints

### Job Scraping
- `POST /jobs/scrape` - Scrape LinkedIn jobs for given title and location
- `POST /jobs/ingest` - Ingest scraped data into AstraDB

### Job Analysis
- `GET /jobs/skills/{job_title}` - Get skills analysis for specific job title
- `GET /jobs/market/{job_title}` - Get market insights for specific job title
- `GET /jobs/search` - Search jobs with filters

### Chat Interface
- `POST /jobs/query` - Query the job recommendation system
- `GET /jobs/` - Job recommendation system home page

### Health Check
- `GET /jobs/health` - System health check

## 🧪 Testing & Evaluation

The system includes comprehensive evaluation using RAGAS metrics:

```python
# Example evaluation usage
from job_recommendation.evaluation.job_evaluation import evaluate_job_context_precision, evaluate_job_response_relevancy

context_score = evaluate_job_context_precision(query, response, retrieved_contexts)
relevancy_score = evaluate_job_response_relevancy(query, response, retrieved_contexts)
```

## 🔒 Security Considerations

- Uses environment variables for sensitive data
- Implements rate limiting for web scraping
- Handles LinkedIn's anti-bot measures
- Validates and sanitizes user inputs
- Respects LinkedIn's terms of service

## 🚀 Deployment

### Docker Deployment
```bash
docker build -t job-recommendation-system .
docker run -p 8000:8000 job-recommendation-system
```

### Kubernetes Deployment
```bash
kubectl apply -f k8/deployment.yaml
kubectl apply -f k8/service.yaml
```

## 📈 Performance Optimizations

- Implements caching for frequently accessed data
- Uses batch processing for large data sets
- Implements pagination for web scraping
- Optimizes vector search queries
- Uses multi-query retrieval for better results

## 🔄 Integration with Existing System

The Job Recommendation System seamlessly integrates with the existing e-commerce product assistant:

- **Shared Infrastructure**: Reuses AstraDB, model loaders, and configuration
- **Consistent Patterns**: Follows same code patterns and naming conventions
- **Unified API**: Extends existing FastAPI application
- **Shared Resources**: Uses same environment variables and configuration

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/job-enhancement`)
3. Commit your changes (`git commit -m 'Add job market analysis feature'`)
4. Push to the branch (`git push origin feature/job-enhancement`)
5. Open a Pull Request

## 📝 License

This project is licensed under the Proprietary License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Anil Reddaboina**
- GitHub: [@anil-reddaboina](https://github.com/anil-reddaboina)

## 🙏 Acknowledgments

- LangChain team for the amazing framework
- DataStax for AstraDB vector database
- Google AI for embedding models
- Groq for high-performance LLM inference
- LinkedIn for providing job market data

---

## 📚 Additional Resources

- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [AstraDB Documentation](https://docs.datastax.com/en/astra/)
- [RAGAS Evaluation](https://docs.ragas.io/)
- [LinkedIn Jobs API](https://docs.microsoft.com/en-us/linkedin/)

---

*Built with ❤️ using modern AI technologies for intelligent job market analysis*
