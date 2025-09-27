import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(project_root))

from typing import Annotated, Sequence, TypedDict, Literal
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages

# Import from existing modules
from product_assistant.utils.model_loader import ModelLoader
from product_assistant.utils.config_loader import load_config
from langgraph.checkpoint.memory import MemorySaver

# Import job-specific modules
from job_recommendation.retriever.job_retrieval import JobRetriever
from job_recommendation.prompt_library.job_prompts import JobPromptRegistry, JobPromptType

class JobAgenticRAG:
    """Job-specific Agentic RAG pipeline using LangGraph."""

    class AgentState(TypedDict):
        messages: Annotated[Sequence[BaseMessage], add_messages]
        job_title: str
        location: str
        query_type: str

    def __init__(self):
        """Initialize the job RAG system."""
        print("Initializing JobAgenticRAG...")
        self.retriever_obj = JobRetriever()
        self.model_loader = ModelLoader()
        self.llm = self.model_loader.load_llm()
        self.config = load_config()
        self.checkpointer = MemorySaver()
        self.workflow = self._build_workflow()
        self.app = self.workflow.compile(checkpointer=self.checkpointer)

    def _format_job_docs(self, docs) -> str:
        """Format job documents for display."""
        if not docs:
            return "No relevant job postings found."
        
        formatted_chunks = []
        for i, d in enumerate(docs, 1):
            meta = d.metadata or {}
            formatted = f"""
Job #{i}:
Title: {meta.get('job_title', 'N/A')}
Company: {meta.get('job_company', 'N/A')}
Location: {meta.get('job_location', 'N/A')}
Skills: {meta.get('job_skills', 'N/A')}
Salary: {meta.get('job_salary', 'N/A')}
Posted Date: {meta.get('job_posted_date', 'N/A')}
URL: {meta.get('job_url', 'N/A')}
Description: {d.page_content[:300]}...
"""
            formatted_chunks.append(formatted)
        
        return "\n".join(formatted_chunks)

    def _classify_query_type(self, query: str) -> str:
        """Classify the type of query to determine appropriate processing."""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ["skill", "skills", "technical", "programming", "technology"]):
            return "skills_analysis"
        elif any(word in query_lower for word in ["market", "trend", "salary", "demand", "opportunity"]):
            return "market_insights"
        elif any(word in query_lower for word in ["find", "search", "job", "position", "opening"]):
            return "job_search"
        elif any(word in query_lower for word in ["career", "advice", "path", "development", "growth"]):
            return "career_advice"
        else:
            return "general"

    def _extract_job_info(self, query: str) -> tuple:
        """Extract job title and location from query."""
        # Simple extraction - can be enhanced with NER
        job_title = None
        location = None
        
        # Look for common patterns
        import re
        
        # Extract job title patterns
        title_patterns = [
            r"(?:for|as|position of|role of)\s+([A-Za-z\s]+?)(?:\s+in|\s+at|\s+for|\s*$)",
            r"(?:looking for|searching for|find)\s+([A-Za-z\s]+?)(?:\s+in|\s+at|\s+for|\s*$)",
            r"([A-Za-z\s]+?)\s+(?:jobs?|positions?|roles?)"
        ]
        
        for pattern in title_patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                job_title = match.group(1).strip()
                break
        
        # Extract location patterns
        location_patterns = [
            r"(?:in|at|from)\s+([A-Za-z\s,]+?)(?:\s*$|\s+for|\s+with)",
            r"(?:location|based in|located in)\s+([A-Za-z\s,]+?)(?:\s*$|\s+for|\s+with)"
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                location = match.group(1).strip()
                break
        
        return job_title, location

    # ---------- Workflow Nodes ----------
    def _job_assistant(self, state: AgentState):
        """Main assistant node that routes queries."""
        print("--- JOB ASSISTANT ---")
        messages = state["messages"]
        last_message = messages[-1].content
        
        # Extract job information
        job_title, location = self._extract_job_info(last_message)
        
        # Classify query type
        query_type = self._classify_query_type(last_message)
        
        # Update state
        state["job_title"] = job_title or ""
        state["location"] = location or ""
        state["query_type"] = query_type
        
        # Determine if retrieval is needed
        if any(word in last_message.lower() for word in ["job", "skill", "market", "career", "salary"]):
            return {"messages": [HumanMessage(content="TOOL: job_retriever")]}
        else:
            prompt = ChatPromptTemplate.from_template(
                "You are a helpful job market assistant. Answer the user directly about career and job-related topics.\n\nQuestion: {question}\nAnswer:"
            )
            chain = prompt | self.llm | StrOutputParser()
            response = chain.invoke({"question": last_message})
            return {"messages": [HumanMessage(content=response)]}

    def _job_retriever(self, state: AgentState):
        """Retrieve relevant job postings."""
        print("--- JOB RETRIEVER ---")
        query = state["messages"][0].content
        job_title = state.get("job_title", "")
        location = state.get("location", "")
        
        # Build search filters
        filters = {}
        if job_title:
            filters["job_title"] = job_title
        if location:
            filters["job_location"] = location
        
        # Retrieve jobs
        docs = self.retriever_obj.search_jobs(query, filters)
        context = self._format_job_docs(docs)
        
        return {"messages": [HumanMessage(content=context)]}

    def _grade_job_documents(self, state: AgentState) -> Literal["generator", "rewriter"]:
        """Grade the relevance of retrieved job documents."""
        print("--- JOB GRADER ---")
        question = state["messages"][0].content
        docs = state["messages"][-1].content
        
        prompt = PromptTemplate(
            template="""You are a grader for job-related queries. 
            Question: {question}
            Job Documents: {docs}
            
            Are these job documents relevant to the question? 
            Consider if they contain relevant job postings, skills, or market information.
            Answer yes or no.""",
            input_variables=["question", "docs"],
        )
        chain = prompt | self.llm | StrOutputParser()
        score = chain.invoke({"question": question, "docs": docs})
        return "generator" if "yes" in score.lower() else "rewriter"

    def _generate_job_response(self, state: AgentState):
        """Generate response based on query type and retrieved documents."""
        print("--- JOB GENERATOR ---")
        question = state["messages"][0].content
        docs = state["messages"][-1].content
        query_type = state.get("query_type", "general")
        
        # Select appropriate prompt based on query type
        if query_type == "skills_analysis":
            prompt_template = JobPromptRegistry.get_prompt(JobPromptType.SKILLS_ANALYSIS)
        elif query_type == "market_insights":
            prompt_template = JobPromptRegistry.get_prompt(JobPromptType.MARKET_INSIGHTS)
        elif query_type == "job_search":
            prompt_template = JobPromptRegistry.get_prompt(JobPromptType.JOB_SEARCH)
        elif query_type == "career_advice":
            prompt_template = JobPromptRegistry.get_prompt(JobPromptType.CAREER_ADVICE)
        else:
            prompt_template = JobPromptRegistry.get_prompt(JobPromptType.JOB_BOT)
        
        prompt = ChatPromptTemplate.from_template(prompt_template)
        chain = prompt | self.llm | StrOutputParser()
        response = chain.invoke({"context": docs, "question": question})
        
        return {"messages": [HumanMessage(content=response)]}

    def _rewrite_job_query(self, state: AgentState):
        """Rewrite unclear job-related queries."""
        print("--- JOB REWRITER ---")
        question = state["messages"][0].content
        
        rewrite_prompt = PromptTemplate(
            template="""Rewrite the following job-related query to be clearer and more specific for job market analysis:
            
            Original query: {question}
            
            Make it more specific about:
            - Job title or role
            - Location if mentioned
            - Specific information needed (skills, salary, companies, etc.)
            
            Rewritten query:""",
            input_variables=["question"],
        )
        
        chain = rewrite_prompt | self.llm | StrOutputParser()
        new_query = chain.invoke({"question": question})
        
        return {"messages": [HumanMessage(content=new_query)]}

    def _build_workflow(self):
        """Build the job RAG workflow."""
        workflow = StateGraph(self.AgentState)
        
        # Add nodes
        workflow.add_node("JobAssistant", self._job_assistant)
        workflow.add_node("JobRetriever", self._job_retriever)
        workflow.add_node("JobGenerator", self._generate_job_response)
        workflow.add_node("JobRewriter", self._rewrite_job_query)
        
        # Add edges
        workflow.add_edge(START, "JobAssistant")
        workflow.add_conditional_edges(
            "JobAssistant",
            lambda state: "JobRetriever" if "TOOL" in state["messages"][-1].content else END,
            {"JobRetriever": "JobRetriever", END: END},
        )
        workflow.add_conditional_edges(
            "JobRetriever",
            self._grade_job_documents,
            {"generator": "JobGenerator", "rewriter": "JobRewriter"},
        )
        workflow.add_edge("JobGenerator", END)
        workflow.add_edge("JobRewriter", "JobAssistant")
        
        return workflow

    def run(self, query: str, thread_id: str = "job_thread") -> str:
        """Run the job RAG workflow for a given query."""
        result = self.app.invoke(
            {"messages": [HumanMessage(content=query)]},
            config={"configurable": {"thread_id": thread_id}}
        )
        return result["messages"][-1].content

    def get_skills_analysis(self, job_title: str, location: str = None) -> str:
        """Get skills analysis for a specific job title and location."""
        query = f"What are the top skills for {job_title}"
        if location:
            query += f" in {location}"
        
        return self.run(query)

    def get_market_insights(self, job_title: str, location: str = None) -> str:
        """Get market insights for a specific job title and location."""
        query = f"What are the market insights for {job_title}"
        if location:
            query += f" in {location}"
        
        return self.run(query)


# Example usage
if __name__ == "__main__":
    job_rag = JobAgenticRAG()
    
    # Test different types of queries
    queries = [
        "What are the top skills for Senior Data Engineer in Germany?",
        "Show me job opportunities for Python Developer",
        "What is the market demand for Machine Learning Engineer?",
        "Give me career advice for transitioning to Data Science"
    ]
    
    for query in queries:
        print(f"\nQuery: {query}")
        print("=" * 50)
        response = job_rag.run(query)
        print(response)
        print("\n" + "=" * 50)
