import streamlit as st
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from job_recommendation.etl.linkedin_scraper import LinkedInJobScraper
from job_recommendation.etl.job_data_ingestion import JobDataIngestion
from job_recommendation.retriever.job_retrieval import JobRetriever
from job_recommendation.workflow.job_rag_workflow import JobAgenticRAG
import pandas as pd
import os

# Page configuration
st.set_page_config(
    page_title="Job Recommendation System",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #0077b5, #005885);
        color: white;
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
    }
    
    .feature-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
    
    .success-message {
        background: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 5px;
        border: 1px solid #c3e6cb;
    }
    
    .error-message {
        background: #f8d7da;
        color: #721c24;
        padding: 1rem;
        border-radius: 5px;
        border: 1px solid #f5c6cb;
    }
    
    .info-message {
        background: #d1ecf1;
        color: #0c5460;
        padding: 1rem;
        border-radius: 5px;
        border: 1px solid #bee5eb;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🛒 Job Recommendation System</h1>
        <p>AI-powered LinkedIn job analysis and career insights</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a page",
        ["Job Scraping", "Data Ingestion", "Job Analysis", "Career Chat"]
    )
    
    if page == "Job Scraping":
        job_scraping_page()
    elif page == "Data Ingestion":
        data_ingestion_page()
    elif page == "Job Analysis":
        job_analysis_page()
    elif page == "Career Chat":
        career_chat_page()

def job_scraping_page():
    st.header("📥 LinkedIn Job Scraping")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        <div class="info-message">
            <h4>🔍 How it works:</h4>
            <ul>
                <li>Enter a job title and location</li>
                <li>Choose the number of pages to scrape</li>
                <li>Click "Start Scraping" to extract job data</li>
                <li>Data will be saved to CSV format</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        # Scraping form
        with st.form("scraping_form"):
            st.subheader("Scraping Parameters")
            
            col1, col2 = st.columns(2)
            with col1:
                job_title = st.text_input(
                    "Job Title",
                    placeholder="e.g., Senior Data Engineer",
                    help="Enter the job title you want to search for"
                )
            
            with col2:
                location = st.text_input(
                    "Location",
                    placeholder="e.g., Germany",
                    help="Enter the location for job search"
                )
            
            st.subheader("LinkedIn Credentials")
            email = st.text_input(
                "LinkedIn Email",
                placeholder="e.g., user@example.com",
                help="Your LinkedIn email address"
            )
            password = st.text_input(
                "LinkedIn Password",
                type="password",
                help="Your LinkedIn password"
            )
            
            max_pages = st.slider(
                "Maximum Pages",
                min_value=1,
                max_value=5,
                value=2,
                help="Number of pages to scrape (more pages = more jobs but longer time)"
            )
            
            submitted = st.form_submit_button("🚀 Start Scraping", use_container_width=True)
            
            if submitted:
                if job_title and location and email and password:
                    with st.spinner("Scraping LinkedIn jobs..."):
                        try:
                            scraper = LinkedInJobScraper()
                            jobs_data = scraper.scrape_linkedin_jobs(
                                job_title=job_title,
                                location=location,
                                max_pages=max_pages,
                                email=email,
                                password=password
                            )
                            
                            if jobs_data:
                                # Save to CSV
                                filename = f"linkedin_jobs_{job_title.replace(' ', '_')}_{location.replace(' ', '_')}.csv"
                                scraper.save_to_csv(jobs_data, f"data/{filename}")
                                
                                st.markdown(f"""
                                <div class="success-message">
                                    <h4>✅ Scraping Complete!</h4>
                                    <p><strong>Jobs Found:</strong> {len(jobs_data)}</p>
                                    <p><strong>File Saved:</strong> {filename}</p>
                                </div>
                                """, unsafe_allow_html=True)
                                
                                # Display sample data
                                st.subheader("📊 Sample Job Data")
                                df = pd.DataFrame(jobs_data, columns=[
                                    "Job Title", "Job Description", "Job Location", "Job Skills",
                                    "Job Salary", "Job Company", "Job Website", "Job URL",
                                    "Job Posted Date", "Job Posted By", "Job Posted By URL"
                                ])
                                st.dataframe(df.head(), use_container_width=True)
                                
                            else:
                                st.markdown("""
                                <div class="error-message">
                                    <h4>❌ No Jobs Found</h4>
                                    <p>Please try different search terms or check your internet connection.</p>
                                </div>
                                """, unsafe_allow_html=True)
                                
                        except Exception as e:
                            st.markdown(f"""
                            <div class="error-message">
                                <h4>❌ Scraping Failed</h4>
                                <p>Error: {str(e)}</p>
                            </div>
                            """, unsafe_allow_html=True)
                else:
                    st.error("Please fill in all required fields: Job Title, Location, Email, and Password.")
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h4>📋 Scraped Data Fields</h4>
            <ul>
                <li>Job Title</li>
                <li>Job Description</li>
                <li>Job Location</li>
                <li>Job Skills</li>
                <li>Job Salary</li>
                <li>Job Company</li>
                <li>Job Website</li>
                <li>Job URL</li>
                <li>Job Posted Date</li>
                <li>Job Posted By</li>
                <li>Job Posted By URL</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

def data_ingestion_page():
    st.header("📥 Data Ingestion")
    
    st.markdown("""
    <div class="info-message">
        <h4>🔄 Data Ingestion Process:</h4>
        <ol>
            <li>Load scraped job data from CSV files</li>
            <li>Transform data into LangChain Documents</li>
            <li>Generate embeddings using Google's text-embedding-004</li>
            <li>Store documents in AstraDB vector database</li>
            <li>Enable semantic search and retrieval</li>
        </ol>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if st.button("🚀 Start Data Ingestion", use_container_width=True):
            with st.spinner("Ingesting job data into AstraDB..."):
                try:
                    ingestion = JobDataIngestion()
                    ingestion.run_pipeline()
                    
                    st.markdown("""
                    <div class="success-message">
                        <h4>✅ Data Ingestion Complete!</h4>
                        <p>Job data has been successfully stored in AstraDB vector database.</p>
                        <p>You can now use the Job Analysis and Career Chat features.</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                except Exception as e:
                    st.markdown(f"""
                    <div class="error-message">
                        <h4>❌ Ingestion Failed</h4>
                        <p>Error: {str(e)}</p>
                        <p>Please ensure you have scraped job data first and configured your environment variables.</p>
                    </div>
                    """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h4>🔧 Requirements</h4>
            <ul>
                <li>CSV file with job data</li>
                <li>AstraDB configuration</li>
                <li>Google API key</li>
                <li>Environment variables set</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

def job_analysis_page():
    st.header("📊 Job Analysis")
    
    st.markdown("""
    <div class="info-message">
        <h4>🔍 Analysis Features:</h4>
        <ul>
            <li>Skills analysis for specific job titles</li>
            <li>Market insights and trends</li>
            <li>Salary information</li>
            <li>Company analysis</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Skills Analysis")
        
        with st.form("skills_form"):
            job_title_skills = st.text_input(
                "Job Title for Skills Analysis",
                placeholder="e.g., Senior Data Engineer",
                help="Enter the job title to analyze required skills"
            )
            
            location_skills = st.text_input(
                "Location (Optional)",
                placeholder="e.g., Germany",
                help="Enter location to filter analysis"
            )
            
            submitted_skills = st.form_submit_button("🔍 Analyze Skills", use_container_width=True)
            
            if submitted_skills and job_title_skills:
                with st.spinner("Analyzing skills..."):
                    try:
                        retriever = JobRetriever()
                        skills_analysis = retriever.get_skills_analysis(job_title_skills, location_skills)
                        
                        st.markdown(f"""
                        <div class="success-message">
                            <h4>📈 Skills Analysis Results</h4>
                            <p><strong>Job Title:</strong> {skills_analysis['job_title']}</p>
                            <p><strong>Location:</strong> {skills_analysis['location'] or 'All locations'}</p>
                            <p><strong>Total Jobs Analyzed:</strong> {skills_analysis['total_jobs']}</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Display top skills
                        if skills_analysis['top_skills']:
                            st.subheader("🏆 Top 5 Skills")
                            for i, (skill, count) in enumerate(skills_analysis['top_skills'], 1):
                                st.metric(f"{i}. {skill}", f"{count} occurrences")
                        else:
                            st.info("No skills data available for this job title.")
                            
                    except Exception as e:
                        st.error(f"Analysis failed: {str(e)}")
    
    with col2:
        st.subheader("Market Insights")
        
        with st.form("market_form"):
            job_title_market = st.text_input(
                "Job Title for Market Analysis",
                placeholder="e.g., Senior Data Engineer",
                help="Enter the job title to analyze market trends"
            )
            
            location_market = st.text_input(
                "Location (Optional)",
                placeholder="e.g., Germany",
                help="Enter location to filter analysis"
            )
            
            submitted_market = st.form_submit_button("📊 Get Market Insights", use_container_width=True)
            
            if submitted_market and job_title_market:
                with st.spinner("Analyzing market..."):
                    try:
                        retriever = JobRetriever()
                        market_insights = retriever.get_job_market_insights(job_title_market, location_market)
                        
                        st.markdown(f"""
                        <div class="success-message">
                            <h4>📊 Market Insights</h4>
                            <p><strong>Job Title:</strong> {market_insights['job_title']}</p>
                            <p><strong>Location:</strong> {market_insights['location'] or 'All locations'}</p>
                            <p><strong>Total Jobs:</strong> {market_insights['total_jobs']}</p>
                            <p><strong>Companies:</strong> {len(market_insights['companies'])}</p>
                            <p><strong>Locations:</strong> {len(market_insights['locations'])}</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Display companies
                        if market_insights['companies']:
                            st.subheader("🏢 Top Companies")
                            for company in market_insights['companies'][:5]:
                                st.write(f"• {company}")
                                
                    except Exception as e:
                        st.error(f"Market analysis failed: {str(e)}")

def career_chat_page():
    st.header("💬 Career Chat")
    
    st.markdown("""
    <div class="info-message">
        <h4>🤖 AI Career Assistant</h4>
        <p>Ask questions about jobs, skills, market trends, or career advice. The AI will provide intelligent responses based on the scraped job data.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Hello! I'm your AI job market assistant. I can help you with job opportunities, skills analysis, market insights, and career advice. What would you like to know?"
            }
        ]
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask about jobs, skills, or career advice..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get AI response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    job_rag = JobAgenticRAG()
                    response = job_rag.run(prompt)
                    st.markdown(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                except Exception as e:
                    error_msg = f"Sorry, I encountered an error: {str(e)}"
                    st.markdown(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
    
    # Example queries
    st.subheader("💡 Example Queries")
    example_queries = [
        "What are the top skills for Senior Data Engineer in Germany?",
        "Show me job opportunities for Python Developer",
        "What is the market demand for Machine Learning Engineer?",
        "Give me career advice for transitioning to Data Science",
        "What companies are hiring Data Engineers?",
        "What is the average salary for Software Engineer?"
    ]
    
    cols = st.columns(2)
    for i, query in enumerate(example_queries):
        with cols[i % 2]:
            if st.button(f"💬 {query}", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": query})
                st.rerun()

if __name__ == "__main__":
    main()
