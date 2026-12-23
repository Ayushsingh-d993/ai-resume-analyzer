
def display_pipeline_results(result):

    print("\n")
    print("=" * 60)
    print("             AI RESUME ANALYSIS REPORT")
    print("=" * 60)

    skills = result["skills"]
    print("\n[1] EXTRACTED SKILLS")
    print("-" * 60)

    for category, skill_list in skills.items():
        print(f"\n{category.replace('_', ' ').title()}:")
        for skill in skill_list:
            print(f"  - {skill}")

    feedback = result["feedback"]
    print("\n\n[2] RESUME FEEDBACK")
    print("-" * 60)

    print(f"\nOverall Score: {feedback.overall_score}/100")
    print("\nResume Summary:")
    print(feedback.resume_summary)

    print("\nStrengths:")
    for item in feedback.strengths:
        print(f"  + {item}")

    print("\nWeaknesses:")
    for item in feedback.weaknesses:
        print(f"  - {item}")

    print("\nSkills Feedback:")
    print(feedback.skills_feedback)

    print("\nExperience Feedback:")
    print(feedback.experience_feedback)

    print("\nATS Compatibility:")
    print(feedback.ats_compatibility)

    print("\nMissing Keywords:")
    for item in feedback.missing_keywords:
        print(f"  - {item}")

    print("\nImprovement Suggestions:")
    for item in feedback.improvement_suggestions:
        print(f"  * {item}")

    print("\nSection Scores:")
    for section in feedback.section_scores:
        print(f"\n  {section.section_name}: {section.score}/100")
        print(f"  Feedback: {section.feedback}")

    print("\nFinal Recommendation:")
    print(feedback.final_recommendation)

    optimized = result["optimized_resume"]

    print("\n\n[3] OPTIMIZED RESUME")
    print("-" * 60)

    if optimized is not None:

        print("\nTechnical Skills:")
        for skill in optimized.technical_skills:
            print(f"  - {skill}")

        print("\nWork Experience:")
        for experience in optimized.work_experience:
            print(f"  - {experience}")

        print("\nProjects:")
        for project in optimized.projects:
            print(f"  - {project}")

        print("\nMissing Information:")
        for item in optimized.missing_information:
            print(f"  - {item}")

        print("\nOptimization Changes:")
        for item in optimized.optimization_changes:
            print(f"  - {item}")

        print("\nComplete Optimized Resume:")
        print(optimized.optimized_resume)

    else:
        print("\nResume optimization was skipped by the user.")
        print("Your original resume has not been modified.")

    cover_letter = result["cover_letter"]

    print("\n\n[4] GENERATED COVER LETTER")
    print("-" * 60)

    print(f"\nCandidate: {cover_letter.candidate_name}")
    print(f"Position: {cover_letter.job_title}")
    print(f"Company: {cover_letter.company_name}")
    print(f"Subject: {cover_letter.subject}")

    print("\nCover Letter Content:")
    print(cover_letter.cover_letter)

    print("\n")
    print("=" * 60)
    print("           ANALYSIS COMPLETED")
    print("=" * 60)
