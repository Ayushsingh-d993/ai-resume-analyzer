
const resumeFile = document.getElementById("resume-file");
const dropZone = document.getElementById("drop-zone");
const browseBtn = document.getElementById("browse-btn");
const uploadStatus = document.getElementById("upload-status");

const searchBtn = document.getElementById("search-jobs-btn");
const jobStatus = document.getElementById("job-status");
const jobList = document.getElementById("job-list");

const analyzeBtn = document.getElementById("analyze-btn");
const analysisStatus = document.getElementById("analysis-status");

let resumeId = null;
let searchId = null;
let selectedJobIndex = null;
let currentJobs = [];

async function apiRequest(url, options = {}) {
    const response = await fetch(url, options);

    let data;
    try {
        data = await response.json();
    } catch {
        throw new Error("Server not respoded.");
    }
    if (!response.ok) {
        throw new Error(data.error || data.message || "Request failed.");
    }

    return data;
}

function showStatus(element, message, isError = false) {
    element.textContent = message;
    element.style.color = isError ? "#dc2626" : "#16a34a";
}
function getReadableText(value) {
    if (value === null || value === undefined) return "";

    if (typeof value === "string") return value;
    if (typeof value === "number" || typeof value === "boolean") {
        return String(value);
    }

    if (Array.isArray(value)) {
        return value.map(getReadableText).filter(Boolean).join("\n");
    }

    if (typeof value === "object") {
        return Object.entries(value)
            .map(([key, item]) => {
                const readableKey = key.replaceAll("_", " ");
                return `${readableKey}: ${getReadableText(item)}`;
            })
            .join("\n\n");
    }

    return String(value);
}
browseBtn.addEventListener("click", () => resumeFile.click());

resumeFile.addEventListener("change", () => {
    if (resumeFile.files.length) {
        uploadResume(resumeFile.files[0]);
    }
});

dropZone.addEventListener("dragover", (event) => {
    event.preventDefault();
    dropZone.classList.add("drag-over");
});

dropZone.addEventListener("dragleave", () => {
    dropZone.classList.remove("drag-over");
});

dropZone.addEventListener("drop", (event) => {
    event.preventDefault();
    dropZone.classList.remove("drag-over");

    const file = event.dataTransfer.files[0];
    if (file) uploadResume(file);
});

async function uploadResume(file) {
    if (!file.name.toLowerCase().endsWith(".pdf")) {
        showStatus(uploadStatus, "Please select a PDF file.", true);
        return;
    }
    if (file.size > 10 * 1024 * 1024) {
        showStatus(uploadStatus, "File size 10MB se kam honi chahiye.", true);
        return;
    }

    const formData = new FormData();
    formData.append("resume", file);

    showStatus(uploadStatus, "Uploading resume...");

    try {
        const data = await apiRequest("/api/upload", {
            method: "POST",
            body: formData
        });

        resumeId = data.resume_id;
        showStatus(
            uploadStatus,
            `✓ ${file.name} uploaded successfully!`
        );
    } catch (error) {
        showStatus(uploadStatus, error.message, true);
    }
}
searchBtn.addEventListener("click", searchJobs);

async function searchJobs() {
    const jobTitle = document.getElementById("job-title").value.trim();
    const location = document.getElementById("location").value.trim();
    const experience = document.getElementById("experience").value;
    const remoteOnly = document.getElementById("remote-only").checked;

    if (!jobTitle) {
        showStatus(jobStatus, "Please enter a job title.", true);
        return;
    }
    searchBtn.disabled = true;
    showStatus(jobStatus, "Searching for jobs...");
    jobList.innerHTML = "";

    try {
        const data = await apiRequest("/api/jobs", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                job_title: jobTitle,
                location: location || "India",
                experience_level: experience || "",
                remote_only: remoteOnly
            })
        });
        searchId = data.search_id;
        currentJobs = data.jobs || [];
        selectedJobIndex = null;

        document.getElementById("jobs-container").classList.remove("hidden");
        renderJobs(currentJobs);

        showStatus(
            jobStatus,
            `${currentJobs.length} jobs found. Select one job to continue.`
        );
    } catch (error) {
        showStatus(jobStatus, error.message, true);
    } finally {
        searchBtn.disabled = false;
    }
}

function renderJobs(jobs) {
    jobList.innerHTML = "";

    if (!jobs.length) {
        jobList.textContent = "No jobs found. Try another search.";
        return;
    }

    jobs.forEach((job, index) => {
        const card = document.createElement("div");
        card.className = "job-card";

        const title = document.createElement("h3");
        title.textContent = job.job_title || "Job Title";

        const company = document.createElement("p");
        company.textContent = job.company_name || "Company not specified";

        const location = document.createElement("p");
        location.textContent = job.location || "Location not specified";

        const description = document.createElement("p");
        description.textContent =
            (job.job_description || "No description available.").slice(0, 250);

        const actions = document.createElement("div");
        actions.className = "job-actions";

        const selectButton = document.createElement("button");
        selectButton.type = "button";
        selectButton.className = "select-job-btn";
        selectButton.textContent =
            selectedJobIndex === index ? "Selected ✓" : "Select Job";

        selectButton.addEventListener("click", () => {
            selectedJobIndex = index;
            renderJobs(currentJobs);
        });

        if (job.job_url) {
            const link = document.createElement("a");
            link.href = job.job_url;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.textContent = "View Job";
            link.className = "view-job-link";
            actions.appendChild(link);
        }

        actions.appendChild(selectButton);

        card.append(title, company, location, description, actions);
        jobList.appendChild(card);
    });
}
analyzeBtn.addEventListener("click", analyzeResume);

async function analyzeResume() {
    if (!resumeId) {
        showStatus(analysisStatus, "Please upload your resume first.", true);
        return;
    }

    if (!searchId || selectedJobIndex === null) {
        showStatus(analysisStatus, "Please search and select a job first.", true);
        return;
    }

    const candidateName =
        document.getElementById("candidate-name").value.trim();

    const optimize =
        document.getElementById("optimize-resume").checked;
        console.log("Optimization selected:", optimize);

    analyzeBtn.disabled = true;
    showStatus(analysisStatus, "AI is analyzing your resume. Please wait...");

    try {
        const data = await apiRequest("/api/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                resume_id: resumeId,
                search_id: searchId,
                candidate_name: candidateName,
                job_index: selectedJobIndex,
                optimize: optimize
            })
        });

        displayResults(data);

        showStatus(analysisStatus, "✓ Resume analysis completed!");

        document.getElementById("results-section")
            .scrollIntoView({ behavior: "smooth" });

    } catch (error) {
        let message = error.message;

        if (message.includes("429")) {
            message = "AI service is busy. Please wait a few seconds and try again.";
        }

        showStatus(analysisStatus, message, true);
    } finally {
        analyzeBtn.disabled = false;
    }
}

function displayResults(data) {
    document.getElementById("results-section").classList.remove("hidden");

    const skillsContainer = document.getElementById("skills-content");
    const feedbackContainer = document.getElementById("feedback-content");
    const optimizedContainer = document.getElementById("optimized-content");
    const coverContainer = document.getElementById("cover-content");

    skillsContainer.innerHTML = "";
    feedbackContainer.innerHTML = "";
    optimizedContainer.innerHTML = "";
    coverContainer.innerHTML = "";

  
    renderReadableContent(skillsContainer, data.skills, "skills");
    renderReadableContent(feedbackContainer, data.feedback, "feedback");
    const optimizedData = data.optimized_resume;

    const optimizedText =
        typeof optimizedData === "string"
            ? optimizedData
            : (optimizedData?.optimized_resume || "");

    if (optimizedText) {
        const lines = optimizedText.split(/\r?\n/);

        const sectionHeadings = [
            "professional summary",
            "summary",
            "experience",
            "work experience",
            "education",
            "technical skills",
            "skills",
            "projects",
            "certifications",
            "achievements"
        ];

        lines.forEach(line => {
            const trimmedLine = line.trim();

            if (!trimmedLine) {
                const spacing = document.createElement("div");
                spacing.className = "resume-spacing";
                optimizedContainer.appendChild(spacing);
                return;
            }

            const element = document.createElement("p");

            if (
                sectionHeadings.includes(trimmedLine.toLowerCase()) ||
                /^[A-Z][A-Z\s&/()-]{2,}$/.test(trimmedLine)
            ) {
                element.className = "resume-heading";
            } else if (/^[•\-*]\s*/.test(trimmedLine)) {
                element.className = "resume-bullet";
            } else {
                element.className = "resume-line";
            }

            element.textContent = trimmedLine.replace(/^[•*-]\s*/, "• ");
            optimizedContainer.appendChild(element);
        });
    } else {
        optimizedContainer.textContent = "Optimized resume not generated.";
    }

    document.getElementById("optimized-result").classList.toggle(
        "hidden",
        !optimizedText
    );

    let coverData = data.cover_letter;

    if (coverData && typeof coverData === "object") {
        coverData = coverData.cover_letter || coverData.content || coverData;
    }

    const coverText = typeof coverData === "string"
        ? coverData
        : getReadableText(coverData);

    coverContainer.textContent =
        coverText || "Cover letter not generated.";


    setupDownload(
        "download-resume-btn",
        optimizedText,
        "optimized_resume.txt"
    );

    setupDownload(
        "download-cover-btn",
        coverText,
        "cover_letter.txt"
    );
}


function renderReadableContent(container, value, type) {
    if (value === null || value === undefined) {
        container.textContent = "No information available.";
        return;
    }

    if (type === "skills") {
        if (typeof value !== "object") {
            addSkillChips(container, [value]);
            return;
        }

        Object.entries(value).forEach(([key, item]) => {
            const section = document.createElement("div");
            section.className = "skill-category";

            const heading = document.createElement("h4");
            heading.textContent = key.replaceAll("_", " ")
                .replace(/\b\w/g, letter => letter.toUpperCase());

            section.appendChild(heading);

            const skills = Array.isArray(item) ? item : [item];
            addSkillChips(section, skills);

            container.appendChild(section);
        });

        return;
    }

    if (typeof value !== "object") {
        container.textContent = String(value);
        return;
    }

    Object.entries(value).forEach(([key, item]) => {
        const section = document.createElement("div");
        section.className = "report-item";

        const heading = document.createElement("h4");
        heading.textContent = key.replaceAll("_", " ")
            .replace(/\b\w/g, letter => letter.toUpperCase());

        section.appendChild(heading);

        if (Array.isArray(item)) {
            const list = document.createElement("ul");

            item.forEach(entry => {
                const li = document.createElement("li");
                li.textContent = getReadableText(entry);
                list.appendChild(li);
            });

            section.appendChild(list);
        } else if (item && typeof item === "object") {
            renderReadableContent(section, item, type);
        } else {
            const paragraph = document.createElement("p");
            paragraph.textContent = String(item ?? "Not available");
            section.appendChild(paragraph);
        }

        container.appendChild(section);
    });
}

function addSkillChips(container, skills) {
    const chipList = document.createElement("div");
    chipList.className = "skill-chip-list";

    skills.forEach(skill => {
        if (skill === null || skill === undefined) return;

        const chip = document.createElement("span");
        chip.className = "skill-chip";
        chip.textContent = getReadableText(skill);

        chipList.appendChild(chip);
    });

    container.appendChild(chipList);
}


function setupDownload(buttonId, content, filename) {
    const button = document.getElementById(buttonId);

    button.onclick = () => {
        if (!content) return;

        const blob = new Blob([content], {
            type: "text/plain;charset=utf-8"
        });

        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");

        link.href = url;
        link.download = filename;
        link.click();

        URL.revokeObjectURL(url);
    };
}
