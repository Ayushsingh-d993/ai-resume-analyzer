
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from typing import List
from langchain_core.output_parsers import PydanticOutputParser
from langchain_groq import ChatGroq

load_dotenv()

model = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)

class ResumeSkills(BaseModel):

    programming_languages: List[str] = Field(
        default_factory=list,
        description="Programming languages found in the resume"
    )

    frameworks_and_libraries: List[str] = Field(
        default_factory=list,
        description="Frameworks and libraries found in the resume"
    )

    databases: List[str] = Field(
        default_factory=list,
        description="Database technologies found in the resume"
    )

    tools_and_platforms: List[str] = Field(
        default_factory=list,
        description="Development tools, cloud platforms and technologies"
    )

    technical_skills: List[str] = Field(
        default_factory=list,
        description="Other technical skills found in the resume"
    )

    soft_skills: List[str] = Field(
        default_factory=list,
        description="Soft skills demonstrated or explicitly mentioned"
    )

    all_skills: List[str] = Field(
        default_factory=list,
        description="Complete deduplicated list of extracted skills"
    )


parser = PydanticOutputParser(
    pydantic_object=ResumeSkills
)

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are an expert AI Resume Skill Extraction Agent.

Extract all relevant skills from the provided resume.

IMPORTANT:
You MUST return all seven fields in the output.

Required fields:
1. programming_languages
2. frameworks_and_libraries
3. databases
4. tools_and_platforms
5. technical_skills
6. soft_skills
7. all_skills

Rules:
- Extract only skills supported by the resume.
- Never invent skills.
- Avoid duplicate skills.
- Return an empty list if a category has no skills.
- all_skills must contain all extracted skills without duplicates.
- Every field must be included in the response.

Return valid JSON only.

{format_instructions}
"""
    ),
    (
        "human",
        """
Extract skills from this resume:

{resume_text}
"""
    )
])



def extract_skills(resume_text: str) -> dict:

    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text is empty.")

    final_prompt = prompt.invoke({
        "resume_text": resume_text,
        "format_instructions": parser.get_format_instructions()
    })

    response = model.invoke(final_prompt)

    result = parser.parse(response.content)

    skills = result.model_dump()

   
    all_skills = []

    for category in [
        "programming_languages",
        "frameworks_and_libraries",
        "databases",
        "tools_and_platforms",
        "technical_skills",
        "soft_skills"
    ]:
        for skill in skills[category]:
            if skill.lower() not in [
                existing.lower() for existing in all_skills
            ]:
                all_skills.append(skill)

    skills["all_skills"] = all_skills

    return skills
