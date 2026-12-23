
import os
import re
import requests
from dotenv import load_dotenv
from job_models import (JobSearchRequest, JobListing, JobSearchResponse
)

load_dotenv()

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")

API_URL = "https://jsearch.p.rapidapi.com/search-v2"

def categorize_experience(job):
    required_experience = job.get("job_required_experience") or {}

    if isinstance(required_experience, dict):
        months = required_experience.get(
            "required_experience_in_months"
        )
        if months is not None:
            try:
                years = float(months) / 12
                if years <= 0:
                    return "Fresher"
                elif years <= 1:
                    return "Entry Level"
                elif years <= 2:
                    return "Junior"
                elif years <= 5:
                    return "Mid Level"
                else:
                    return "Senior"
            except (ValueError, TypeError):
                pass

    title = job.get("job_title") or ""
    description = job.get("job_description") or ""

    text = f"{title} {description}".lower()

    if re.search(r"\b(lead|team lead|tech lead|manager)\b", text):
        return "Lead"

    if re.search(
        r"\b(fresher|freshers|graduate trainee|no experience|"
        r"0 years? experience|entry level)\b",
        text
    ):
        return "Fresher / Entry Level"

    if re.search(r"\b(1\s*[-–]\s*2|1 to 2)\s*years?\b", text):
        return "Junior"

    if re.search(r"\b(3\s*[-–]\s*5|3 to 5)\s*years?\b", text):
        return "Mid Level"

    if re.search(r"\b(5\+|6\+|7\+|8\+)\s*years?\b", text):
        return "Senior"

    return "Not Specified"

def search_jobs(search_request: JobSearchRequest):
    if not RAPIDAPI_KEY:
        raise ValueError(
            "API key not found! Check your .env file."
        )
    query = f"{search_request.job_title} jobs"

    experience_keywords = {
        "fresher": "fresher entry level graduate trainee",
        "entry level": "entry level junior graduate",
        "junior": "junior 1 to 2 years experience",
        "mid level": "mid level 3 to 5 years experience",
        "senior": "senior 5+ years experience",
        "lead": "lead team lead experienced"
    }

    if search_request.experience_level:
        level = search_request.experience_level.value.lower()
        query += " " + experience_keywords.get(level, "")

    query += f" in {search_request.location}"

    headers = {
        "x-rapidapi-key": RAPIDAPI_KEY,
        "x-rapidapi-host": "jsearch.p.rapidapi.com"
    }
    params = {
        "query": query,
        "num_pages": "1",
        "country": "in"
    }

    if search_request.remote_only:
        params["work_from_home"] = "true"

    print("\nSearching for jobs...")
    print("Search Query:", query)

    try:
        response = requests.get(
            API_URL,
            headers=headers,
            params=params,
            timeout=30
        )
        print("\nAPI Status Code:", response.status_code)

        if response.status_code != 200:
            print("\nAPI Error:", response.text[:1500])
            return JobSearchResponse(total_jobs=0, jobs=[])

        data = response.json()

        if data.get("status") != "OK":
            print("\nAPI returned an unsuccessful response:")
            print(data)
            return JobSearchResponse(total_jobs=0, jobs=[])

        raw_jobs = data.get("data", [])

        if isinstance(raw_jobs, dict):
            raw_jobs = raw_jobs.get("jobs", [])

        jobs = []

        for job in raw_jobs:
            experience_level = categorize_experience(job)
            job_listing = JobListing(
                job_title=job.get("job_title") or "Not provided",
                company_name=job.get("employer_name") or "Not provided",
                location=(
                    (job.get("job_city") or "Unknown")
                    + ", "
                    + (job.get("job_country") or "Unknown")
                ),

                job_description=job.get("job_description") or "",
                employment_type=job.get("job_employment_type"),
                experience_level=experience_level,
                job_url=(
                    job.get("job_apply_link")
                    or job.get("job_google_link")
                    or ""
                )
            )

            jobs.append(job_listing)

        return JobSearchResponse(
            total_jobs=len(jobs),
            jobs=jobs
        )

    except requests.exceptions.Timeout:
        print("\nError: API request timed out.")
        return JobSearchResponse(total_jobs=0, jobs=[])

    except requests.exceptions.ConnectionError:
        print("\nError: Check your internet connection.")
        return JobSearchResponse(total_jobs=0, jobs=[])

    except requests.exceptions.RequestException as e:
        print("\nRequest Error:", e)
        return JobSearchResponse(total_jobs=0, jobs=[])

    except ValueError as e:
        print("\nInvalid API response:", e)
        return JobSearchResponse(total_jobs=0, jobs=[])

def display_jobs(result: JobSearchResponse):

    print("\n" + "=" * 50)
    print(f"TOTAL JOBS FOUND: {result.total_jobs}")
    print("=" * 50)

    if not result.jobs:
        print("\nSorry! No jobs found.")
        return

    for index, job in enumerate(result.jobs, start=1):

        print(f"\n{'=' * 50}")
        print(f"JOB {index}")
        print(f"{'=' * 50}")

        print(f"Title: {job.job_title}")
        print(f"Company: {job.company_name}")
        print(f"Location: {job.location}")
        print(f"Employment Type: {job.employment_type}")
        print(f"Experience Level: {job.experience_level}")

        print("\nDescription:")
        print(
            job.job_description[:300] + "..."
            if job.job_description
            else "Description not available."
        )

        print(f"\nApply Here: {job.job_url}")

def main():

    print("\n===== AI JOB SEARCH =====")

    job_title = input("\nEnter job title: ").strip()
    location = input("Enter location: ").strip()

    print("\nExperience Categories:")
    print("1. Fresher")
    print("2. Entry Level")
    print("3. Junior")
    print("4. Mid Level")
    print("5. Senior")
    print("6. Lead")
    print("7. Any Experience Level")

    experience_options = {
        "1": "fresher",
        "2": "entry level",
        "3": "junior",
        "4": "mid level",
        "5": "senior",
        "6": "lead",
        "7": None
    }
    experience_choice = input(
        "\nSelect experience level (1-7): "
    ).strip()

    remote = input(
        "Remote jobs only? (y/n): "
    ).strip().lower()

    if not job_title:
        print("\nPlease enter a job title.")
        return

    if experience_choice not in experience_options:
        print("\nInvalid experience selection.")
        return

    search_request = JobSearchRequest(
        job_title=job_title,
        location=location or "India",
        experience_level=experience_options[experience_choice],
        remote_only=remote == "y"
    )

    result = search_jobs(search_request)
    display_jobs(result)

if __name__ == "__main__":
    main()
