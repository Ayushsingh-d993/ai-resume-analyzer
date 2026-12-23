
from skill_extractor import extract_skills
from Reseme_feedback import generate_resume_feedback
from Resume_optimizer import optimize_resume
from cover_letter import generate_cover_letter
from output_formatter import display_pipeline_results
from job_search import search_jobs, display_jobs
from job_models import JobSearchRequest, ExperienceLevel
from resume_parser import extract_text_from_pdf


# JOB SELECTION

def select_job():
    print("\n========== JOB SEARCH ==========")

    job_title = input("\nEnter job title: ").strip()
    location = input("Enter location (default India): ").strip()

    if not job_title:
        print("\nPlease enter a job title.")
        return None

    print("\nExperience Categories:")
    print("1. Fresher")
    print("2. Entry Level")
    print("3. Junior")
    print("4. Mid Level")
    print("5. Senior")
    print("6. Lead")
    print("7. Any Experience Level")

    experience_options = {
        "1": ExperienceLevel.FRESHER,
        "2": ExperienceLevel.ENTRY_LEVEL,
        "3": ExperienceLevel.JUNIOR,
        "4": ExperienceLevel.MID_LEVEL,
        "5": ExperienceLevel.SENIOR,
        "6": ExperienceLevel.LEAD,
        "7": None
    }

    experience_choice = input(
        "\nSelect experience level (1-7): "
    ).strip()

    if experience_choice not in experience_options:
        print("\nInvalid experience selection.")
        return None

    remote = input(
        "Remote jobs only? (y/n): "
    ).strip().lower()

    search_request = JobSearchRequest(
        job_title=job_title,
        location=location or "India",
        experience_level=experience_options[experience_choice],
        remote_only=remote == "y"
    )

    result = search_jobs(search_request)
    display_jobs(result)

    if not result.jobs:
        print("\nNo jobs available to select.")
        return None

    try:
        selected_index = int(
            input("\nEnter job number to select: ")
        )

        if selected_index < 1 or selected_index > len(result.jobs):
            print("\nInvalid job number.")
            return None

    except ValueError:
        print("\nPlease enter a valid number.")
        return None

    selected_job = result.jobs[selected_index - 1]

    print("\n========== SELECTED JOB ==========")
    print("Job Title:", selected_job.job_title)
    print("Company:", selected_job.company_name)
    print("Location:", selected_job.location)
    print("Experience:", selected_job.experience_level)
    print("Apply Link:", selected_job.job_url)

    if not selected_job.job_description.strip():
        print("\nSelected job does not have a description.")
        return None

    return selected_job


# MAIN RESUME PIPELINE

def run_resume_pipeline(
    resume_text: str,
    job_description: str,
    candidate_name: str,
    job_title: str,
    company_name: str,
    optimize_choice: bool = False
):

    print("\n[1/4] Extracting skills...")

    skills = extract_skills(resume_text)

    print("Skills extracted successfully!")

    print("\n[2/4] Analyzing resume...")

    feedback = generate_resume_feedback(
        resume_text=resume_text,
        job_description=job_description,
        skills=skills
    )

    print("Resume feedback generated successfully!")

    optimized_resume = None

    if optimize_choice:

        print("\n[3/4] Optimizing resume...")

        optimized_resume = optimize_resume(
            resume_text=resume_text,
            skills=skills,
            feedback=feedback.model_dump(),
            job_description=job_description
        )

        print("Resume optimized successfully!")

        cover_letter_resume = optimized_resume.optimized_resume

    else:

        print("\nResume optimization skipped.")

        cover_letter_resume = resume_text


    print("\n[4/4] Generating cover letter...")

    cover_letter = generate_cover_letter(
        candidate_name=candidate_name,
        resume_text=cover_letter_resume,
        skills=skills,
        job_title=job_title,
        company_name=company_name,
        job_description=job_description
    )

    print("Cover letter generated successfully!")

    return {
        "skills": skills,
        "feedback": feedback,
        "optimized_resume": optimized_resume,
        "cover_letter": cover_letter
    }


# MAIN APPLICATION

def main():

    print("\n========== AI RESUME ANALYZER ==========\n")

    candidate_name = input("Enter candidate name: ").strip()

    resume_text = input("\nPaste your resume text: ").strip()

    if not candidate_name or not resume_text:
        print("\nCandidate name and resume text are required.")
        return

    selected_job = select_job()

    if selected_job is None:
        print("\nWorkflow stopped. No job selected.")
        return

    result = run_resume_pipeline(
        resume_text=resume_text,
        job_description=selected_job.job_description,
        candidate_name=candidate_name,
        job_title=selected_job.job_title,
        company_name=selected_job.company_name,
        optimize_choice=True
    )

    display_pipeline_results(result)


if __name__ == "__main__":
    main()
