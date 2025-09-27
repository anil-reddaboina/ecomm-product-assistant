from enum import Enum
from typing import Dict

class JobPromptType(Enum):
    """Enum for different types of job-related prompts."""
    JOB_BOT = "job_bot"
    SKILLS_ANALYSIS = "skills_analysis"
    MARKET_INSIGHTS = "market_insights"
    JOB_SEARCH = "job_search"
    CAREER_ADVICE = "career_advice"

class JobPromptRegistry:
    """Registry for job-specific prompts."""
    
    PROMPTS: Dict[JobPromptType, Dict[str, str]] = {
        JobPromptType.JOB_BOT: {
            "template": """You are a helpful job market assistant specializing in LinkedIn job analysis and career insights.

Context: {context}

Question: {question}

Please provide a comprehensive response that includes:
1. Relevant job postings with key details
2. Top skills analysis if applicable
3. Market insights and trends
4. Actionable career advice

Format your response in a clear, structured manner with tables when appropriate.""",
            "description": "Main prompt for job-related queries"
        },
        
        JobPromptType.SKILLS_ANALYSIS: {
            "template": """You are a career analyst specializing in technical skills analysis.

Based on the following job postings, analyze and extract the most in-demand skills:

Job Postings: {context}

Question: {question}

Please provide:
1. Top 5 most frequently mentioned technical skills
2. Skill frequency analysis
3. Emerging skills trends
4. Skill recommendations for career development

Format the response as a structured analysis with clear rankings.""",
            "description": "Prompt for skills analysis queries"
        },
        
        JobPromptType.MARKET_INSIGHTS: {
            "template": """You are a job market analyst providing insights on career opportunities and market trends.

Job Market Data: {context}

Question: {question}

Please analyze and provide:
1. Market demand indicators
2. Salary trends and ranges
3. Geographic distribution of opportunities
4. Company insights
5. Career growth prospects

Present your analysis with data-driven insights and actionable recommendations.""",
            "description": "Prompt for market insights queries"
        },
        
        JobPromptType.JOB_SEARCH: {
            "template": """You are a job search assistant helping users find relevant opportunities.

Available Job Postings: {context}

User Query: {question}

Please provide:
1. Matching job opportunities
2. Job requirements and qualifications
3. Application tips
4. Salary expectations
5. Company information

Format the response with clear job listings and practical advice.""",
            "description": "Prompt for job search queries"
        },
        
        JobPromptType.CAREER_ADVICE: {
            "template": """You are a career counselor providing personalized career guidance.

Career Data: {context}

Question: {question}

Please provide:
1. Career path analysis
2. Skill gap identification
3. Learning recommendations
4. Industry insights
5. Professional development advice

Offer personalized, actionable career advice based on current market data.""",
            "description": "Prompt for career advice queries"
        }
    }
    
    @classmethod
    def get_prompt(cls, prompt_type: JobPromptType) -> str:
        """Get prompt template by type."""
        return cls.PROMPTS[prompt_type]["template"]
    
    @classmethod
    def get_description(cls, prompt_type: JobPromptType) -> str:
        """Get prompt description by type."""
        return cls.PROMPTS[prompt_type]["description"]
    
    @classmethod
    def list_prompts(cls) -> Dict[str, str]:
        """List all available prompts with descriptions."""
        return {prompt_type.value: cls.get_description(prompt_type) 
                for prompt_type in JobPromptType}

# Skills extraction prompt for LLM-based skill extraction
SKILLS_EXTRACTION_PROMPT = """
Extract technical skills from the following job description. 
Focus on programming languages, frameworks, tools, and technologies.

Job Description: {job_description}

Please extract and list all technical skills mentioned, separated by commas.
Only include technical skills, not soft skills or general requirements.

Skills:
"""

# Job formatting prompt for structured output
JOB_FORMATTING_PROMPT = """
Format the following job information into a structured table format.

Job Data: {job_data}

Please format as a table with the following columns:
- Job Title
- Company
- Location
- Skills
- Salary
- Posted Date
- URL

Ensure the information is clear and well-organized.
"""

# Market analysis prompt
MARKET_ANALYSIS_PROMPT = """
Analyze the following job market data and provide insights.

Job Market Data: {market_data}

Please provide:
1. Top 5 most in-demand skills
2. Average salary range
3. Most active companies
4. Geographic distribution
5. Market trends

Format your analysis clearly with data points and insights.
"""
