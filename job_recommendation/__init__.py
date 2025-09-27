"""
Job Recommendation System

A sophisticated LinkedIn job scraping and recommendation system that extends the existing e-commerce product assistant architecture.

Features:
- LinkedIn Job Scraping: Automated extraction of job postings with comprehensive metadata
- Vector Database Storage: Intelligent storage and retrieval using AstraDB
- Skill Analysis: Automated extraction and analysis of required technical skills
- Market Insights: Real-time job market analysis and trends
- Agentic RAG: Intelligent query processing using LangGraph workflows

Module Structure:
- etl/: Data extraction and ingestion pipelines
- retriever/: Vector retrieval and search functionality
- workflow/: LangGraph-based agentic workflows
- router/: FastAPI endpoints for job queries
- prompt_library/: Job-specific prompt templates
- utils/: Utility functions and helpers
- evaluation/: RAGAS evaluation metrics for job queries
"""

__version__ = "1.0.0"
__author__ = "Anil Reddaboina"
