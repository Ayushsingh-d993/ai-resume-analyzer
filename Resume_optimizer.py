
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field
from typing import List
load_dotenv()

model = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.1
)

class ResumeOptimization(BaseModel):

    professional_summary: str = Field(
        description="Improved professional summary"
    )
    technical_skills: List[str] = Field(
        description="Organized technical skills supported by the original resume"
    )
    work_experience: List[str] = Field(
        description="Improved work experience descriptions"
    )
    projects: List[str] = Field(
        description="Improved project descriptions"
    )
    missing_information: List[str] = Field(
        description="Important information the candidate should provide"
    )
    optimization_changes: List[str] = Field(
        description="Changes made to improve the resume"
    )
    optimized_resume: str = Field(
        description="""
    Complete professional ATS-friendly resume as plain text.

    Formatting requirements:
    - Candidate name at the top.
    - Contact details below the name.
    - Clear uppercase section headings.
    - Blank line between sections.
    - Bullet points using • for experience and projects.
    - Consistent spacing.
    - No JSON, markdown code fences, or explanations.
    - Do not include missing information or optimization notes.
    """
    )
parser = PydanticOutputParser(
    pydantic_object=ResumeOptimization
)
prompt = ChatPromptTemplate.from_messages([

    ("system", """
You are an expert professional resume writer and ATS optimization specialist.

Your task is to create a polished, professional, ATS-friendly resume using the candidate's original resume, extracted skills, feedback, and target job description.

STRICT RULES:

1. Preserve all genuine candidate information.
2. Never invent companies, job titles, dates, qualifications, skills, achievements, or metrics.
3. Use professional language and strong action verbs.
4. Include relevant job keywords only when supported by the original resume.
5. Correct grammar, spelling, and sentence structure.
6. Keep the resume concise, readable, and recruiter-friendly.
7. Do not include missing information or optimization notes inside the resume itself.

RESUME STRUCTURE:

Create the optimized_resume field using this exact section order:

CANDIDATE NAME

Contact Information

PROFESSIONAL SUMMARY
Write a concise professional summary.

TECHNICAL SKILLS
Organize relevant skills into readable categories where possible.

WORK EXPERIENCE
For each role, include:
- Job title
- Company name
- Employment dates, if available
- 3–5 achievement-focused bullet points where supported by the original information.

PROJECTS
For each project, include:
- Project name
- Technologies used, if available
- 
{format_instructions}
"""),

    ("human", """
ORIGINAL RESUME:
{resume_text}

EXTRACTED SKILLS:
{skills}

RESUME FEEDBACK:
{feedback}

TARGET JOB DESCRIPTION:
{job_description}
""")
])

def optimize_resume(resume_text: str, skills: dict, feedback: dict, job_description: str) -> ResumeOptimization:
    final_prompt = prompt.invoke({
        "resume_text": resume_text, 
        "skills": str(skills),
        "feedback": str(feedback),
        "job_description": job_description,
        "format_instructions": parser.get_format_instructions()
    })

    response = model.invoke(final_prompt)
    result = parser.parse(response.content)
    return result
