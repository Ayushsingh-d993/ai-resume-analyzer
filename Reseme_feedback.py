
from dotenv import load_dotenv
from typing import List, Optional
from skill_extractor import extract_skills
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_groq import ChatGroq
load_dotenv()

model = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)

class SectionScore(BaseModel):
    section_name: str = Field(
        description="Name of resume section"
    )
    score: int = Field(
        ge=0,
        le=100,
        description="Section score out of 100"
    )
    feedback: str = Field(
        description="Feedback about this section"
    )

class ResumeFeedback(BaseModel):
    overall_score: int = Field(
        ge=0,
        le=100,
        description="Overall resume score out of 100"
    )
    resume_summary: str = Field(
        description="Short summary of resume quality"
    )
    strengths: List[str] = Field(
        description="Strong points of the resume"
    )
    weaknesses: List[str] = Field(
        description="Weak points of the resume"
    )
    skills_feedback: str = Field(
        description="Analysis of technical and soft skills"
    )
    experience_feedback: str = Field(
        description="Feedback on work experience and projects"
    )
    ats_compatibility: str = Field(
        description="ATS readability and compatibility feedback"
    )
    missing_keywords: List[str] = Field(
        description="Relevant job keywords missing from resume"
    )
    improvement_suggestions: List[str] = Field(
        description="Actionable suggestions to improve resume"
    )
    section_scores: List[SectionScore] = Field(
        description="Individual resume section scores"
    )
    final_recommendation: str = Field(
        description="Overall recommendation for the candidate"
    )

parser = PydanticOutputParser(
    pydantic_object=ResumeFeedback
)
prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are an expert AI Resume Reviewer and ATS Consultant.

Your task is to carefully analyze a candidate's resume
and provide honest, detailed, professional feedback.

ANALYSIS RULES:

1. Evaluate resume structure and clarity.
2. Analyze technical and soft skills.
3. Review projects and work experience.
4. Check grammar and professional language.
5. Evaluate ATS readability.
6. Identify missing relevant keywords.
7. Highlight strengths and weaknesses.
8. Give practical improvement suggestions.
9. Evaluate each resume section separately.
10. Never invent candidate experience or skills.
11. Do not penalize a candidate for missing information
    that is not relevant to the target role.
12. If no job description is provided, perform
    a general resume review.
13. Do not assume that a resume is ATS-compatible
    just because its text is readable.
14. Base all scores on evidence in the resume.

SCORING:

Give an overall score between 0 and 100.

Use these general guidelines:
90-100: Excellent
80-89: Very Good
70-79: Good
60-69: Needs Improvement
Below 60: Requires Significant Improvement
Keep feedback constructive and specific.

{format_instructions}
"""
    ),

    (
        "human",
        """
Analyze the following candidate resume.


RESUME TEXT:
{resume_text}


TARGET JOB DESCRIPTION:
{job_description}

EXTRACTED SKILLS:
{skills}

Provide complete resume feedback.
"""
    )
])

def generate_resume_feedback(
    resume_text: str,
    job_description: Optional[str] = None,
    skills: Optional[dict] = None
) -> ResumeFeedback:

    if skills is None:
        skills = extract_skills(resume_text)
    final_prompt = prompt.invoke({
        "resume_text": resume_text,
        "skills": skills,
        "job_description": job_description
        if job_description and job_description.strip()
        else "No specific job description provided. Perform a general resume review.",
        "format_instructions": parser.get_format_instructions()
    })

    response = model.invoke(final_prompt)
    result = parser.parse(response.content)
    return result

