"""Sample data for UI preview and basic demo flows."""

from __future__ import annotations

SAMPLE_PARSED_RESUME = {
    "contact": {
        "name": "John Doe",
        "email": "john.doe@email.com",
        "phone": "+1 (555) 123-4567",
        "location": "San Francisco, CA",
        "linkedin": "linkedin.com/in/johndoe",
    },
    "summary": (
        "Results-driven AI Engineer with 5+ years of experience designing and deploying "
        "machine learning systems at scale. Expertise in NLP, LLMs, and cloud-native MLOps."
    ),
    "skills": [
        "Python",
        "Machine Learning",
        "NLP",
        "LLM",
        "TensorFlow",
        "PyTorch",
        "AWS",
        "Docker",
        "Kubernetes",
        "SQL",
        "FastAPI",
        "LangChain",
        "RAG",
        "Git",
        "Agile",
        "REST APIs",
        "Data Pipelines",
        "CI/CD",
    ],
    "experience": [
        {
            "title": "Senior AI Engineer",
            "company": "Tech Solutions Inc.",
            "dates": "Jan 2021 – Present",
            "bullets": [
                "Led development of production NLP pipelines serving 2M+ users daily.",
                "Designed and deployed LLM-based chatbot reducing support tickets by 40%.",
                "Mentored team of 4 engineers on MLOps best practices.",
            ],
        },
        {
            "title": "ML Engineer",
            "company": "DataCorp",
            "dates": "Jun 2019 – Dec 2020",
            "bullets": [
                "Built recommendation engine improving CTR by 25%.",
                "Implemented automated model retraining pipeline on AWS SageMaker.",
            ],
        },
        {
            "title": "Junior Data Scientist",
            "company": "StartupXYZ",
            "dates": "Aug 2018 – May 2019",
            "bullets": [
                "Developed sentiment analysis models for social media monitoring.",
            ],
        },
    ],
    "education": [
        "M.S. Computer Science, Stanford University, 2018",
        "B.S. Mathematics, UC Berkeley, 2016",
    ],
}

SAMPLE_JD_INSIGHTS = {
    "role": "Senior AI Engineer",
    "experience_level": "5+ Years",
    "must_have": ["Python", "LLMs", "LangChain", "RAG", "AWS", "Docker", "MLOps"],
    "nice_to_have": ["PyTorch", "TensorFlow", "FastAPI", "Kubernetes", "CI/CD"],
    "responsibilities": [
        "Design and deploy production LLM applications",
        "Build RAG pipelines for enterprise knowledge bases",
        "Collaborate with product teams on AI feature roadmap",
        "Optimize model inference latency and cost",
        "Mentor junior engineers on ML best practices",
    ],
}

SAMPLE_RESULTS = {
    "ats_score": 85,
    "status": "Great Match!",
    "breakdown": {
        "Skills Match": 90,
        "Experience Match": 80,
        "Keyword Match": 82,
        "Overall Match": 85,
    },
    "missing_skills": ["Kubernetes", "Lambda", "Fine-tuning"],
    "preview": """JOHN DOE
john.doe@email.com | +1 (555) 123-4567 | San Francisco, CA

PROFESSIONAL SUMMARY
Results-driven Senior AI Engineer with 5+ years building production LLM and NLP systems.
Expert in LangChain, RAG pipelines, and cloud-native MLOps on AWS.

SKILLS
Python • LLMs • LangChain • RAG • NLP • TensorFlow • PyTorch • AWS • Docker • FastAPI • MLOps

EXPERIENCE
Senior AI Engineer | Tech Solutions Inc. | Jan 2021 – Present
• Led development of production NLP pipelines serving 2M+ users daily
• Designed LLM-based chatbot reducing support tickets by 40%
• Built RAG knowledge base system for enterprise document search
• Mentored team of 4 engineers on MLOps best practices

ML Engineer | DataCorp | Jun 2019 – Dec 2020
• Built recommendation engine improving CTR by 25%
• Implemented automated model retraining pipeline on AWS SageMaker

EDUCATION
M.S. Computer Science, Stanford University, 2018
B.S. Mathematics, UC Berkeley, 2016""",
}

SAMPLE_JD_TEXT = """Senior AI Engineer

We are looking for a Senior AI Engineer to join our team.

Requirements:
- 5+ years of experience in machine learning and NLP
- Strong proficiency in Python, LLMs, LangChain, and RAG
- Experience with AWS, Docker, and MLOps pipelines
- Nice to have: PyTorch, TensorFlow, FastAPI, Kubernetes

Responsibilities:
- Design and deploy production LLM applications
- Build RAG pipelines for enterprise knowledge bases
- Collaborate with product teams on AI feature roadmap
- Optimize model inference latency and cost
- Mentor junior engineers on ML best practices"""
