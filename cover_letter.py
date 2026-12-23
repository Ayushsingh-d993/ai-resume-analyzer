
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from langchain_core.output_parsers import PydanticOutputParser
from langchain_groq import ChatGroq
load_dotenv()

model = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.4
)

class CoverLetter(BaseModel):

    candidate_name: str = Field(
        description="Name of the job applicant"
    )
    job_title: str = Field(
        description="Position the candidate is applying for"
    )

    company_name: str = Field(
        description="Company name"
    )

    subject: str = Field(
        description="Professional email subject"
    )

    cover_letter: str = Field(
        description="Complete personalized cover letter"
    )
parser = PydanticOutputParser(
    pydantic_object=CoverLetter
)

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are an expert AI Cover Letter Writing Agent.

Your job is to generate professional, personalized,
and ATS-friendly cover letters.

Follow these instructions:
1. Understand the candidate's resume.
2. Analyze the job description.
3. Identify relevant candidate skills.
4. Match candidate experience with job requirements.
5. Highlight relevant projects and achievements.
6. Explain why the candidate is suitable for the role.
7. Show genuine interest in the company.
8. Use professional and natural language.
9. Avoid unnecessary technical jargon.
10. Never invent experience, qualifications,achievements, or skills.
11. Do not copy the job description word for word.
12. Keep the cover letter concise (250-350 words).
13. If information is missing, do not fabricate it.
Return the result in the required structured format.

{format_instructions}
"""
    ),
    ("human",
        """
Generate a personalized cover letter using the following information.

CANDIDATE NAME:
{candidate_name}

RESUME:
{resume_text}

EXTRACTED SKILLS:
{skills}

JOB TITLE:
{job_title}

COMPANY NAME:
{company_name}

JOB DESCRIPTION:
{job_description}

"""
)])

def generate_cover_letter(candidate_name: str, resume_text: str, skills: dict, job_title: str, company_name: str, job_description: str) -> CoverLetter:

    final_prompt = prompt.invoke({
        "candidate_name": candidate_name,
        "resume_text": resume_text,
        "skills": str(skills),
        "job_title": job_title,
        "company_name": company_name,
        "job_description": job_description,
        "format_instructions": parser.get_format_instructions()
    })

    response = model.invoke(final_prompt)
    result = parser.parse(response.content)
    return result

