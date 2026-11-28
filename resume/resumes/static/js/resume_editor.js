// ==========================================
// RESUME EDITOR - LIVE PREVIEW
// ==========================================


// ==========================================
// PERSONAL INFORMATION INPUTS
// ==========================================

const fullNameInput = document.getElementById("id_full_name");
const emailInput = document.getElementById("id_email");
const phoneInput = document.getElementById("id_phone");
const locationInput = document.getElementById("id_location");

const linkedinInput = document.getElementById("id_linkedin");
const githubInput = document.getElementById("id_github");
const portfolioInput = document.getElementById("id_portfolio");

const summaryInput = document.getElementById("id_summary");


// ==========================================
// PERSONAL INFORMATION PREVIEW
// ==========================================

const previewName = document.getElementById("preview-name");
const previewContact = document.getElementById("preview-contact");
const previewSummary = document.getElementById("preview-summary");


// ==========================================
// FULL NAME
// ==========================================

if (fullNameInput && previewName) {

    fullNameInput.addEventListener("input", function () {

        previewName.textContent = fullNameInput.value;

    });

}


// ==========================================
// SUMMARY
// ==========================================

if (summaryInput && previewSummary) {

    summaryInput.addEventListener("input", function () {

        previewSummary.textContent = summaryInput.value;

    });

}


// ==========================================
// CONTACT PREVIEW
// ==========================================

function updateContactPreview() {

    if (!previewContact) {
        return;
    }

    previewContact.innerHTML = "";

    const contactItems = [];


    // EMAIL

    if (emailInput) {

        const email = emailInput.value.trim();

        if (email !== "") {

            contactItems.push({
                type: "text",
                value: email
            });

        }

    }


    // PHONE

    if (phoneInput) {

        const phone = phoneInput.value.trim();

        if (phone !== "") {

            contactItems.push({
                type: "text",
                value: phone
            });

        }

    }


    // LOCATION

    if (locationInput) {

        const location = locationInput.value.trim();

        if (location !== "") {

            contactItems.push({
                type: "text",
                value: location
            });

        }

    }


    // LINKEDIN

    if (linkedinInput) {

        const linkedin = linkedinInput.value.trim();

        if (linkedin !== "") {

            contactItems.push({
                type: "link",
                text: "LinkedIn",
                value: linkedin
            });

        }

    }


    // GITHUB

    if (githubInput) {

        const github = githubInput.value.trim();

        if (github !== "") {

            contactItems.push({
                type: "link",
                text: "GitHub",
                value: github
            });

        }

    }


    // PORTFOLIO

    if (portfolioInput) {

        const portfolio = portfolioInput.value.trim();

        if (portfolio !== "") {

            contactItems.push({
                type: "link",
                text: "Portfolio",
                value: portfolio
            });

        }

    }


    // CREATE CONTACT PREVIEW

    contactItems.forEach(function (item, index) {

        // Separator

        if (index > 0) {

            const separator = document.createElement("span");

            separator.textContent = " | ";

            previewContact.appendChild(separator);

        }


        // Normal text

        if (item.type === "text") {

            const span = document.createElement("span");

            span.textContent = item.value;

            previewContact.appendChild(span);

        }


        // Link

        if (item.type === "link") {

            const link = document.createElement("a");

            link.textContent = item.text;

            link.href = item.value;

            link.target = "_blank";

            link.rel = "noopener noreferrer";

            previewContact.appendChild(link);

        }

    });

}


// ==========================================
// CONTACT EVENT LISTENERS
// ==========================================

if (emailInput) {

    emailInput.addEventListener(
        "input",
        updateContactPreview
    );

}

if (phoneInput) {

    phoneInput.addEventListener(
        "input",
        updateContactPreview
    );

}

if (locationInput) {

    locationInput.addEventListener(
        "input",
        updateContactPreview
    );

}

if (linkedinInput) {

    linkedinInput.addEventListener(
        "input",
        updateContactPreview
    );

}

if (githubInput) {

    githubInput.addEventListener(
        "input",
        updateContactPreview
    );

}

if (portfolioInput) {

    portfolioInput.addEventListener(
        "input",
        updateContactPreview
    );

}


// ==========================================
// SHARED HELPERS
// ==========================================

function formatMonthYear(dateValue) {

    if (!dateValue) {
        return "";
    }

    const date = new Date(dateValue + "T00:00:00");

    if (Number.isNaN(date.getTime())) {
        return "";
    }

    return date.toLocaleDateString(
        "en-US",
        {
            month: "short",
            year: "numeric"
        }
    );

}

function formatDateRange(startValue, endValue, isCurrent) {

    const formattedStart = formatMonthYear(startValue);
    const formattedEnd = isCurrent ? "" : formatMonthYear(endValue);

    if (isCurrent) {
        return formattedStart !== ""
            ? formattedStart + " - Present"
            : "Present";
    }

    if (formattedStart !== "" && formattedEnd !== "") {
        return formattedStart + " - " + formattedEnd;
    }

    if (formattedStart !== "") {
        return formattedStart + " - Present";
    }

    if (formattedEnd !== "") {
        return formattedEnd;
    }

    return "";

}

function toggleSavedPreviewItem(container, attributeName, activeId) {

    if (!container) {
        return;
    }

    const items = container.querySelectorAll("[" + attributeName + "]");

    items.forEach(function (item) {
        const itemId = item.getAttribute(attributeName);
        item.hidden = activeId !== "" && itemId === activeId;
    });

}

function updateSectionEmptyState(savedContainer, liveContainer, emptyElement) {

    if (!emptyElement) {
        return;
    }

    const hasVisibleSaved = savedContainer
        ? Array.from(savedContainer.children).some(function (child) {
            return !child.hidden;
        })
        : false;

    const hasLiveContent = liveContainer
        ? liveContainer.children.length > 0
        : false;

    emptyElement.hidden = hasVisibleSaved || hasLiveContent;

}

function isSafeHttpUrl(value) {

    if (!value) {
        return false;
    }

    try {
        const parsed = new URL(value);
        return parsed.protocol === "http:" || parsed.protocol === "https:";
    } catch (e) {
        return false;
    }

}


// ==========================================
// EDUCATION INPUTS & CONTROLS
// ==========================================

const educationForm =
    document.getElementById("education-form");

const educationFormTitle =
    document.getElementById("education-form-title");

const educationAction =
    document.getElementById("education-action");

const educationIdInput =
    document.getElementById("education-id");

const educationSubmitBtn =
    document.getElementById("education-submit-btn");

const educationCancelBtn =
    document.getElementById("education-cancel-btn");

const addEducationBtn =
    document.getElementById("add-education-btn");

const educationDegree =
    document.getElementById("education-degree");

const educationInstitution =
    document.getElementById("education-institution");

const educationField =
    document.getElementById("education-field");

const educationStart =
    document.getElementById("education-start");

const educationEnd =
    document.getElementById("education-end");

const educationDescription =
    document.getElementById("education-description");

const previewEducation =
    document.getElementById("preview-education");

const previewEducationLive =
    document.getElementById("preview-education-live");

const previewEducationEmpty =
    document.getElementById("preview-education-empty");


// ==========================================
// EDUCATION LIVE PREVIEW
// ==========================================

function updateEducationPreview() {

    if (!previewEducationLive) {
        return;
    }

    const degree =
        educationDegree ? educationDegree.value.trim() : "";

    const institution =
        educationInstitution ? educationInstitution.value.trim() : "";

    const field =
        educationField ? educationField.value.trim() : "";

    const start =
        educationStart ? educationStart.value : "";

    const end =
        educationEnd ? educationEnd.value : "";

    const description =
        educationDescription ? educationDescription.value.trim() : "";

    const activeId =
        educationIdInput ? educationIdInput.value.trim() : "";

    toggleSavedPreviewItem(
        previewEducation,
        "data-education-id",
        activeId
    );

    previewEducationLive.innerHTML = "";

    const hasContent =
        degree !== "" ||
        institution !== "" ||
        field !== "" ||
        start !== "" ||
        end !== "" ||
        description !== "";

    if (!hasContent) {
        updateSectionEmptyState(
            previewEducation,
            previewEducationLive,
            previewEducationEmpty
        );
        return;
    }

    if (degree !== "") {
        const degreeElement = document.createElement("strong");
        degreeElement.textContent = degree;
        previewEducationLive.appendChild(degreeElement);
    }

    if (institution !== "") {
        const institutionElement = document.createElement("div");
        institutionElement.textContent = institution;
        previewEducationLive.appendChild(institutionElement);
    }

    if (field !== "") {
        const fieldElement = document.createElement("div");
        fieldElement.textContent = field;
        previewEducationLive.appendChild(fieldElement);
    }

    const dateText = formatDateRange(start, end, false);

    if (dateText !== "") {
        const dateElement = document.createElement("div");
        dateElement.textContent = dateText;
        previewEducationLive.appendChild(dateElement);
    }

    if (description !== "") {
        const descriptionElement = document.createElement("p");
        descriptionElement.textContent = description;
        previewEducationLive.appendChild(descriptionElement);
    }

    updateSectionEmptyState(
        previewEducation,
        previewEducationLive,
        previewEducationEmpty
    );

}

function resetEducationForm() {

    if (educationAction) {
        educationAction.value = "add_education";
    }

    if (educationIdInput) {
        educationIdInput.value = "";
    }

    if (educationFormTitle) {
        educationFormTitle.textContent = "Add Education";
    }

    if (educationSubmitBtn) {
        educationSubmitBtn.textContent = "Save Education";
    }

    if (educationCancelBtn) {
        educationCancelBtn.hidden = true;
    }

    if (educationDegree) educationDegree.value = "";
    if (educationInstitution) educationInstitution.value = "";
    if (educationField) educationField.value = "";
    if (educationStart) educationStart.value = "";
    if (educationEnd) educationEnd.value = "";
    if (educationDescription) educationDescription.value = "";

    updateEducationPreview();

}

function loadEducationForEdit(button) {

    if (educationAction) {
        educationAction.value = "edit_education";
    }

    if (educationIdInput) {
        educationIdInput.value = button.dataset.id || "";
    }

    if (educationFormTitle) {
        educationFormTitle.textContent = "Edit Education";
    }

    if (educationSubmitBtn) {
        educationSubmitBtn.textContent = "Update Education";
    }

    if (educationCancelBtn) {
        educationCancelBtn.hidden = false;
    }

    if (educationDegree) educationDegree.value = button.dataset.degree || "";
    if (educationInstitution) educationInstitution.value = button.dataset.institution || "";
    if (educationField) educationField.value = button.dataset.field || "";
    if (educationStart) educationStart.value = button.dataset.start || "";
    if (educationEnd) educationEnd.value = button.dataset.end || "";
    if (educationDescription) educationDescription.value = button.dataset.description || "";

    updateEducationPreview();

    if (educationForm) {
        educationForm.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }

}


// ==========================================
// EDUCATION EVENT LISTENERS
// ==========================================

[
    educationDegree,
    educationInstitution,
    educationField,
    educationStart,
    educationEnd,
    educationDescription
].forEach(function (input) {
    if (input) {
        input.addEventListener("input", updateEducationPreview);
    }
});

if (addEducationBtn) {
    addEducationBtn.addEventListener("click", function () {
        resetEducationForm();
        if (educationDegree) {
            educationDegree.focus();
        }
    });
}

if (educationCancelBtn) {
    educationCancelBtn.addEventListener("click", resetEducationForm);
}

document.querySelectorAll(".edit-education-btn").forEach(function (button) {
    button.addEventListener("click", function () {
        loadEducationForEdit(button);
    });
});


// ==========================================
// EXPERIENCE INPUTS & CONTROLS
// ==========================================

const experienceForm =
    document.getElementById("experience-form");

const experienceFormTitle =
    document.getElementById("experience-form-title");

const experienceAction =
    document.getElementById("experience-action");

const experienceIdInput =
    document.getElementById("experience-id");

const experienceSubmitBtn =
    document.getElementById("experience-submit-btn");

const experienceCancelBtn =
    document.getElementById("experience-cancel-btn");

const addExperienceBtn =
    document.getElementById("add-experience-btn");

const experiencePosition =
    document.getElementById("experience-position");

const experienceCompany =
    document.getElementById("experience-company");

const experienceStart =
    document.getElementById("experience-start");

const experienceEnd =
    document.getElementById("experience-end");

const experienceCurrentlyWorking =
    document.getElementById("experience-currently-working");

const experienceDescription =
    document.getElementById("experience-description");

const previewExperience =
    document.getElementById("preview-experience");

const previewExperienceLive =
    document.getElementById("preview-experience-live");

const previewExperienceEmpty =
    document.getElementById("preview-experience-empty");


// ==========================================
// EXPERIENCE CURRENTLY WORKING TOGGLE
// ==========================================

function toggleExperienceEndDate() {

    if (!experienceCurrentlyWorking || !experienceEnd) {
        return;
    }

    if (experienceCurrentlyWorking.checked) {
        experienceEnd.value = "";
        experienceEnd.disabled = true;
    } else {
        experienceEnd.disabled = false;
    }

}


// ==========================================
// EXPERIENCE LIVE PREVIEW
// ==========================================

function updateExperiencePreview() {

    if (!previewExperienceLive) {
        return;
    }

    const position =
        experiencePosition ? experiencePosition.value.trim() : "";

    const company =
        experienceCompany ? experienceCompany.value.trim() : "";

    const start =
        experienceStart ? experienceStart.value : "";

    const isCurrent =
        experienceCurrentlyWorking ? experienceCurrentlyWorking.checked : false;

    const end =
        !isCurrent && experienceEnd ? experienceEnd.value : "";

    const description =
        experienceDescription ? experienceDescription.value.trim() : "";

    const activeId =
        experienceIdInput ? experienceIdInput.value.trim() : "";

    toggleSavedPreviewItem(
        previewExperience,
        "data-experience-id",
        activeId
    );

    previewExperienceLive.innerHTML = "";

    const hasContent =
        position !== "" ||
        company !== "" ||
        start !== "" ||
        end !== "" ||
        isCurrent ||
        description !== "";

    if (!hasContent) {
        updateSectionEmptyState(
            previewExperience,
            previewExperienceLive,
            previewExperienceEmpty
        );
        return;
    }

    if (position !== "") {
        const positionElement = document.createElement("strong");
        positionElement.textContent = position;
        previewExperienceLive.appendChild(positionElement);
    }

    if (company !== "") {
        const companyElement = document.createElement("div");
        companyElement.textContent = company;
        previewExperienceLive.appendChild(companyElement);
    }

    const dateText = formatDateRange(start, end, isCurrent);

    if (dateText !== "") {
        const dateElement = document.createElement("div");
        dateElement.textContent = dateText;
        previewExperienceLive.appendChild(dateElement);
    }

    if (description !== "") {
        const descriptionElement = document.createElement("p");
        descriptionElement.textContent = description;
        previewExperienceLive.appendChild(descriptionElement);
    }

    updateSectionEmptyState(
        previewExperience,
        previewExperienceLive,
        previewExperienceEmpty
    );

}

function resetExperienceForm() {

    if (experienceAction) {
        experienceAction.value = "add_experience";
    }

    if (experienceIdInput) {
        experienceIdInput.value = "";
    }

    if (experienceFormTitle) {
        experienceFormTitle.textContent = "Add Experience";
    }

    if (experienceSubmitBtn) {
        experienceSubmitBtn.textContent = "Save Experience";
    }

    if (experienceCancelBtn) {
        experienceCancelBtn.hidden = true;
    }

    if (experiencePosition) experiencePosition.value = "";
    if (experienceCompany) experienceCompany.value = "";
    if (experienceStart) experienceStart.value = "";
    if (experienceEnd) experienceEnd.value = "";
    if (experienceCurrentlyWorking) experienceCurrentlyWorking.checked = false;
    if (experienceDescription) experienceDescription.value = "";

    toggleExperienceEndDate();
    updateExperiencePreview();

}

function loadExperienceForEdit(button) {

    if (experienceAction) {
        experienceAction.value = "edit_experience";
    }

    if (experienceIdInput) {
        experienceIdInput.value = button.dataset.id || "";
    }

    if (experienceFormTitle) {
        experienceFormTitle.textContent = "Edit Experience";
    }

    if (experienceSubmitBtn) {
        experienceSubmitBtn.textContent = "Update Experience";
    }

    if (experienceCancelBtn) {
        experienceCancelBtn.hidden = false;
    }

    if (experiencePosition) experiencePosition.value = button.dataset.position || "";
    if (experienceCompany) experienceCompany.value = button.dataset.company || "";
    if (experienceStart) experienceStart.value = button.dataset.start || "";
    if (experienceEnd) experienceEnd.value = button.dataset.end || "";
    if (experienceCurrentlyWorking) {
        experienceCurrentlyWorking.checked =
            button.dataset.currentlyWorking === "true";
    }
    if (experienceDescription) experienceDescription.value = button.dataset.description || "";

    toggleExperienceEndDate();
    updateExperiencePreview();

    if (experienceForm) {
        experienceForm.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }

}


// ==========================================
// EXPERIENCE EVENT LISTENERS
// ==========================================

[
    experiencePosition,
    experienceCompany,
    experienceStart,
    experienceEnd,
    experienceDescription
].forEach(function (input) {
    if (input) {
        input.addEventListener("input", updateExperiencePreview);
    }
});

if (experienceCurrentlyWorking) {
    experienceCurrentlyWorking.addEventListener("change", function () {
        toggleExperienceEndDate();
        updateExperiencePreview();
    });
}

if (addExperienceBtn) {
    addExperienceBtn.addEventListener("click", function () {
        resetExperienceForm();
        if (experiencePosition) {
            experiencePosition.focus();
        }
    });
}

if (experienceCancelBtn) {
    experienceCancelBtn.addEventListener("click", resetExperienceForm);
}

document.querySelectorAll(".edit-experience-btn").forEach(function (button) {
    button.addEventListener("click", function () {
        loadExperienceForEdit(button);
    });
});


// ==========================================
// PROJECTS INPUTS & CONTROLS
// ==========================================

const projectForm =
    document.getElementById("project-form");

const projectFormTitle =
    document.getElementById("project-form-title");

const projectAction =
    document.getElementById("project-action");

const projectIdInput =
    document.getElementById("project-id");

const projectSubmitBtn =
    document.getElementById("project-submit-btn");

const projectCancelBtn =
    document.getElementById("project-cancel-btn");

const addProjectBtn =
    document.getElementById("add-project-btn");

const projectTitle =
    document.getElementById("project-title");

const projectTechnologies =
    document.getElementById("project-technologies");

const projectGithub =
    document.getElementById("project-github");

const projectLive =
    document.getElementById("project-live");

const projectDescription =
    document.getElementById("project-description");

const previewProjects =
    document.getElementById("preview-projects");

const previewProjectLive =
    document.getElementById("preview-project-live");

const previewProjectsEmpty =
    document.getElementById("preview-projects-empty");


// ==========================================
// PROJECTS LIVE PREVIEW
// ==========================================

function appendProjectLinkRow(container, labelText, linkText, urlValue) {

    if (!isSafeHttpUrl(urlValue)) {
        return;
    }

    const row = document.createElement("div");

    const label = document.createElement("span");
    label.className = "preview-inline-label";
    label.textContent = labelText + " ";
    row.appendChild(label);

    const anchor = document.createElement("a");
    anchor.href = urlValue;
    anchor.target = "_blank";
    anchor.rel = "noopener noreferrer";
    anchor.textContent = linkText;
    row.appendChild(anchor);

    container.appendChild(row);

}

function updateProjectPreview() {

    if (!previewProjectLive) {
        return;
    }

    const title =
        projectTitle ? projectTitle.value.trim() : "";

    const technologies =
        projectTechnologies ? projectTechnologies.value.trim() : "";

    const github =
        projectGithub ? projectGithub.value.trim() : "";

    const live =
        projectLive ? projectLive.value.trim() : "";

    const description =
        projectDescription ? projectDescription.value.trim() : "";

    const activeId =
        projectIdInput ? projectIdInput.value.trim() : "";

    toggleSavedPreviewItem(
        previewProjects,
        "data-project-id",
        activeId
    );

    previewProjectLive.innerHTML = "";

    const hasValidGithub = isSafeHttpUrl(github);
    const hasValidLive = isSafeHttpUrl(live);

    const hasContent =
        title !== "" ||
        description !== "" ||
        technologies !== "" ||
        hasValidGithub ||
        hasValidLive;

    if (!hasContent) {
        updateSectionEmptyState(
            previewProjects,
            previewProjectLive,
            previewProjectsEmpty
        );
        return;
    }

    if (title !== "") {
        const titleElement = document.createElement("strong");
        titleElement.className = "preview-project-title";
        titleElement.textContent = title;
        previewProjectLive.appendChild(titleElement);
    }

    if (description !== "") {
        const descriptionElement = document.createElement("p");
        descriptionElement.textContent = description;
        previewProjectLive.appendChild(descriptionElement);
    }

    if (technologies !== "") {
        const techElement = document.createElement("div");
        techElement.className = "preview-project-meta";

        const label = document.createElement("span");
        label.className = "preview-inline-label";
        label.textContent = "Technologies: ";
        techElement.appendChild(label);

        const techText = document.createTextNode(technologies);
        techElement.appendChild(techText);

        previewProjectLive.appendChild(techElement);
    }

    if (hasValidGithub || hasValidLive) {
        const linksContainer = document.createElement("div");
        linksContainer.className = "preview-project-links";

        appendProjectLinkRow(linksContainer, "GitHub:", "View Code", github);
        appendProjectLinkRow(linksContainer, "Live Demo:", "View Project", live);

        previewProjectLive.appendChild(linksContainer);
    }

    updateSectionEmptyState(
        previewProjects,
        previewProjectLive,
        previewProjectsEmpty
    );

}

function resetProjectForm() {

    if (projectAction) {
        projectAction.value = "add_project";
    }

    if (projectIdInput) {
        projectIdInput.value = "";
    }

    if (projectFormTitle) {
        projectFormTitle.textContent = "Add Project";
    }

    if (projectSubmitBtn) {
        projectSubmitBtn.textContent = "Save Project";
    }

    if (projectCancelBtn) {
        projectCancelBtn.hidden = true;
    }

    if (projectTitle) projectTitle.value = "";
    if (projectTechnologies) projectTechnologies.value = "";
    if (projectGithub) projectGithub.value = "";
    if (projectLive) projectLive.value = "";
    if (projectDescription) projectDescription.value = "";

    updateProjectPreview();

}

function loadProjectForEdit(button) {

    if (projectAction) {
        projectAction.value = "edit_project";
    }

    if (projectIdInput) {
        projectIdInput.value = button.dataset.id || "";
    }

    if (projectFormTitle) {
        projectFormTitle.textContent = "Edit Project";
    }

    if (projectSubmitBtn) {
        projectSubmitBtn.textContent = "Update Project";
    }

    if (projectCancelBtn) {
        projectCancelBtn.hidden = false;
    }

    if (projectTitle) projectTitle.value = button.dataset.title || "";
    if (projectTechnologies) projectTechnologies.value = button.dataset.technologies || "";
    if (projectGithub) projectGithub.value = button.dataset.github || "";
    if (projectLive) projectLive.value = button.dataset.live || "";
    if (projectDescription) projectDescription.value = button.dataset.description || "";

    updateProjectPreview();

    if (projectForm) {
        projectForm.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }

}


// ==========================================
// PROJECTS EVENT LISTENERS
// ==========================================

[
    projectTitle,
    projectTechnologies,
    projectGithub,
    projectLive,
    projectDescription
].forEach(function (input) {
    if (input) {
        input.addEventListener("input", updateProjectPreview);
    }
});

if (addProjectBtn) {
    addProjectBtn.addEventListener("click", function () {
        resetProjectForm();
        if (projectTitle) {
            projectTitle.focus();
        }
    });
}

if (projectCancelBtn) {
    projectCancelBtn.addEventListener("click", resetProjectForm);
}

document.querySelectorAll(".edit-project-btn").forEach(function (button) {
    button.addEventListener("click", function () {
        loadProjectForEdit(button);
    });
});


// ==========================================
// SKILLS INPUTS & CONTROLS
// ==========================================

const skillForm =
    document.getElementById("skill-form");

const skillFormTitle =
    document.getElementById("skill-form-title");

const skillAction =
    document.getElementById("skill-action");

const skillIdInput =
    document.getElementById("skill-id");

const skillSubmitBtn =
    document.getElementById("skill-submit-btn");

const skillCancelBtn =
    document.getElementById("skill-cancel-btn");

const addSkillBtn =
    document.getElementById("add-skill-btn");

const skillName =
    document.getElementById("skill-name");

const skillCategory =
    document.getElementById("skill-category");

const previewSkills =
    document.getElementById("preview-skills");

const previewSkillsEmpty =
    document.getElementById("preview-skills-empty");


// ==========================================
// SKILLS LIVE PREVIEW (GROUPED BY CATEGORY)
// ==========================================

function updateSkillsPreview() {

    if (!previewSkills) {
        return;
    }

    const activeId =
        skillIdInput ? skillIdInput.value.trim() : "";

    const liveName =
        skillName ? skillName.value.trim() : "";

    const liveCategory =
        skillCategory ? skillCategory.value.trim() : "";

    const grouped = new Map();

    function addToGroup(categoryValue, nameValue) {
        if (!nameValue) {
            return;
        }
        const label = categoryValue !== "" ? categoryValue : "Other";
        if (!grouped.has(label)) {
            grouped.set(label, []);
        }
        grouped.get(label).push(nameValue);
    }

    document.querySelectorAll(".edit-skill-btn").forEach(function (button) {
        const btnId = button.dataset.id || "";
        if (activeId !== "" && btnId === activeId) {
            return;
        }
        addToGroup(
            (button.dataset.category || "").trim(),
            (button.dataset.name || "").trim()
        );
    });

    if (liveName !== "") {
        addToGroup(liveCategory, liveName);
    }

    previewSkills.innerHTML = "";

    grouped.forEach(function (names, categoryLabel) {
        const groupDiv = document.createElement("div");
        groupDiv.className = "preview-skill-group";

        const categoryEl = document.createElement("strong");
        categoryEl.className = "preview-skill-category";
        categoryEl.textContent = categoryLabel + ":";
        groupDiv.appendChild(categoryEl);

        const namesEl = document.createElement("div");
        namesEl.textContent = names.join(", ");
        groupDiv.appendChild(namesEl);

        previewSkills.appendChild(groupDiv);
    });

    if (previewSkillsEmpty) {
        previewSkillsEmpty.hidden = grouped.size > 0;
    }

}

function resetSkillForm() {

    if (skillAction) {
        skillAction.value = "add_skill";
    }

    if (skillIdInput) {
        skillIdInput.value = "";
    }

    if (skillFormTitle) {
        skillFormTitle.textContent = "Add Skill";
    }

    if (skillSubmitBtn) {
        skillSubmitBtn.textContent = "Save Skill";
    }

    if (skillCancelBtn) {
        skillCancelBtn.hidden = true;
    }

    if (skillName) skillName.value = "";
    if (skillCategory) skillCategory.value = "";

    updateSkillsPreview();

}

function loadSkillForEdit(button) {

    if (skillAction) {
        skillAction.value = "edit_skill";
    }

    if (skillIdInput) {
        skillIdInput.value = button.dataset.id || "";
    }

    if (skillFormTitle) {
        skillFormTitle.textContent = "Edit Skill";
    }

    if (skillSubmitBtn) {
        skillSubmitBtn.textContent = "Update Skill";
    }

    if (skillCancelBtn) {
        skillCancelBtn.hidden = false;
    }

    if (skillName) skillName.value = button.dataset.name || "";
    if (skillCategory) skillCategory.value = button.dataset.category || "";

    updateSkillsPreview();

    if (skillForm) {
        skillForm.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }

}


// ==========================================
// SKILLS EVENT LISTENERS
// ==========================================

[skillName, skillCategory].forEach(function (input) {
    if (input) {
        input.addEventListener("input", updateSkillsPreview);
    }
});

if (addSkillBtn) {
    addSkillBtn.addEventListener("click", function () {
        resetSkillForm();
        if (skillName) {
            skillName.focus();
        }
    });
}

if (skillCancelBtn) {
    skillCancelBtn.addEventListener("click", resetSkillForm);
}

document.querySelectorAll(".edit-skill-btn").forEach(function (button) {
    button.addEventListener("click", function () {
        loadSkillForEdit(button);
    });
});


// ==========================================
// CERTIFICATIONS INPUTS & CONTROLS
// ==========================================

const certificationForm =
    document.getElementById("certification-form");

const certificationFormTitle =
    document.getElementById("certification-form-title");

const certificationAction =
    document.getElementById("certification-action");

const certificationIdInput =
    document.getElementById("certification-id");

const certificationSubmitBtn =
    document.getElementById("certification-submit-btn");

const certificationCancelBtn =
    document.getElementById("certification-cancel-btn");

const addCertificationBtn =
    document.getElementById("add-certification-btn");

const certificationName =
    document.getElementById("certification-name");

const certificationOrganization =
    document.getElementById("certification-organization");

const certificationIssueDate =
    document.getElementById("certification-issue-date");

const certificationCredentialUrl =
    document.getElementById("certification-credential-url");

const previewCertifications =
    document.getElementById("preview-certifications");

const previewCertificationLive =
    document.getElementById("preview-certification-live");

const previewCertificationsEmpty =
    document.getElementById("preview-certifications-empty");


// ==========================================
// CERTIFICATIONS LIVE PREVIEW
// ==========================================

function appendMetaRow(container, labelText, valueText, className) {

    const row = document.createElement("div");
    row.className = className;

    const label = document.createElement("span");
    label.className = "preview-inline-label";
    label.textContent = labelText + " ";
    row.appendChild(label);

    row.appendChild(document.createTextNode(valueText));
    container.appendChild(row);

}

function updateCertificationPreview() {

    if (!previewCertificationLive) {
        return;
    }

    const name =
        certificationName ? certificationName.value.trim() : "";

    const organization =
        certificationOrganization ? certificationOrganization.value.trim() : "";

    const issueDate =
        certificationIssueDate ? certificationIssueDate.value : "";

    const credentialUrl =
        certificationCredentialUrl ? certificationCredentialUrl.value.trim() : "";

    const activeId =
        certificationIdInput ? certificationIdInput.value.trim() : "";

    toggleSavedPreviewItem(
        previewCertifications,
        "data-certification-id",
        activeId
    );

    previewCertificationLive.innerHTML = "";

    const formattedDate = formatMonthYear(issueDate);
    const hasValidCredential = isSafeHttpUrl(credentialUrl);

    const hasContent =
        name !== "" ||
        organization !== "" ||
        formattedDate !== "" ||
        hasValidCredential;

    if (!hasContent) {
        updateSectionEmptyState(
            previewCertifications,
            previewCertificationLive,
            previewCertificationsEmpty
        );
        return;
    }

    if (name !== "") {
        const nameElement = document.createElement("strong");
        nameElement.className = "preview-certification-title";
        nameElement.textContent = name;
        previewCertificationLive.appendChild(nameElement);
    }

    if (organization !== "") {
        appendMetaRow(
            previewCertificationLive,
            "Issued by:",
            organization,
            "preview-certification-meta"
        );
    }

    if (formattedDate !== "") {
        appendMetaRow(
            previewCertificationLive,
            "Issue Date:",
            formattedDate,
            "preview-certification-meta"
        );
    }

    if (hasValidCredential) {
        const linkWrapper = document.createElement("div");
        linkWrapper.className = "preview-certification-links";
        appendProjectLinkRow(
            linkWrapper,
            "Credential:",
            "View Certificate",
            credentialUrl
        );
        previewCertificationLive.appendChild(linkWrapper);
    }

    updateSectionEmptyState(
        previewCertifications,
        previewCertificationLive,
        previewCertificationsEmpty
    );

}

function resetCertificationForm() {

    if (certificationAction) {
        certificationAction.value = "add_certification";
    }

    if (certificationIdInput) {
        certificationIdInput.value = "";
    }

    if (certificationFormTitle) {
        certificationFormTitle.textContent = "Add Certification";
    }

    if (certificationSubmitBtn) {
        certificationSubmitBtn.textContent = "Save Certification";
    }

    if (certificationCancelBtn) {
        certificationCancelBtn.hidden = true;
    }

    if (certificationName) certificationName.value = "";
    if (certificationOrganization) certificationOrganization.value = "";
    if (certificationIssueDate) certificationIssueDate.value = "";
    if (certificationCredentialUrl) certificationCredentialUrl.value = "";

    updateCertificationPreview();

}

function loadCertificationForEdit(button) {

    if (certificationAction) {
        certificationAction.value = "edit_certification";
    }

    if (certificationIdInput) {
        certificationIdInput.value = button.dataset.id || "";
    }

    if (certificationFormTitle) {
        certificationFormTitle.textContent = "Edit Certification";
    }

    if (certificationSubmitBtn) {
        certificationSubmitBtn.textContent = "Update Certification";
    }

    if (certificationCancelBtn) {
        certificationCancelBtn.hidden = false;
    }

    if (certificationName) certificationName.value = button.dataset.name || "";
    if (certificationOrganization) certificationOrganization.value = button.dataset.organization || "";
    if (certificationIssueDate) certificationIssueDate.value = button.dataset.issueDate || "";
    if (certificationCredentialUrl) certificationCredentialUrl.value = button.dataset.credentialUrl || "";

    updateCertificationPreview();

    if (certificationForm) {
        certificationForm.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }

}


// ==========================================
// CERTIFICATIONS EVENT LISTENERS
// ==========================================

[
    certificationName,
    certificationOrganization,
    certificationIssueDate,
    certificationCredentialUrl
].forEach(function (input) {
    if (input) {
        input.addEventListener("input", updateCertificationPreview);
    }
});

if (addCertificationBtn) {
    addCertificationBtn.addEventListener("click", function () {
        resetCertificationForm();
        if (certificationName) {
            certificationName.focus();
        }
    });
}

if (certificationCancelBtn) {
    certificationCancelBtn.addEventListener("click", resetCertificationForm);
}

document.querySelectorAll(".edit-certification-btn").forEach(function (button) {
    button.addEventListener("click", function () {
        loadCertificationForEdit(button);
    });
});


// ==========================================
// TEMPLATE LIVE SWITCHER
// ==========================================

const resumePreviewSheet =
    document.getElementById("resume-preview-sheet");

const activeTemplateBadge =
    document.getElementById("active-template-badge");

const templateRadios =
    document.querySelectorAll(".template-radio");

const templateCards =
    document.querySelectorAll(".template-card");

function applyTemplatePreview(templateKey, templateName) {

    if (!resumePreviewSheet || !templateKey) {
        return;
    }

    Array.from(resumePreviewSheet.classList).forEach(function (cls) {
        if (cls.startsWith("template-")) {
            resumePreviewSheet.classList.remove(cls);
        }
    });

    resumePreviewSheet.classList.add("template-" + templateKey);

    templateCards.forEach(function (card) {
        const isSelected =
            card.getAttribute("data-template-card") === templateKey;
        card.classList.toggle("is-selected", isSelected);
    });

    if (activeTemplateBadge && templateName) {
        activeTemplateBadge.textContent = "Template: " + templateName;
    }

}

templateRadios.forEach(function (radio) {
    radio.addEventListener("change", function () {
        if (radio.checked) {
            applyTemplatePreview(
                radio.value,
                radio.dataset.templateName || radio.value
            );
        }
    });
});


// ==========================================
// AI SUMMARY INLINE GENERATOR
// ==========================================

const aiGenerateSummaryBtn =
    document.getElementById("ai-generate-summary-btn");

const aiInlineTargetRole =
    document.getElementById("ai-inline-target-role");

const aiSummaryStatus =
    document.getElementById("ai-summary-status");

if (aiGenerateSummaryBtn && summaryInput) {
    aiGenerateSummaryBtn.addEventListener("click", async function () {
        const endpointUrl = aiGenerateSummaryBtn.dataset.url;
        if (!endpointUrl) {
            return;
        }

        const csrfInput = document.querySelector(
            "input[name='csrfmiddlewaretoken']"
        );
        const csrfToken = csrfInput ? csrfInput.value : "";

        aiGenerateSummaryBtn.disabled = true;
        if (aiSummaryStatus) {
            aiSummaryStatus.hidden = false;
            aiSummaryStatus.textContent = "Generating summary...";
        }

        try {
            const body = new URLSearchParams();
            body.set(
                "target_role",
                aiInlineTargetRole ? aiInlineTargetRole.value.trim() : ""
            );

            const response = await fetch(endpointUrl, {
                method: "POST",
                headers: {
                    "Content-Type": "application/x-www-form-urlencoded",
                    "X-CSRFToken": csrfToken
                },
                body: body.toString()
            });

            const data = await response.json();
            if (!response.ok) {
                if (aiSummaryStatus) {
                    aiSummaryStatus.textContent =
                        data.error || "Unable to generate summary.";
                }
                return;
            }

            if (data.summary) {
                summaryInput.value = data.summary;
                summaryInput.dispatchEvent(new Event("input"));
            }

            if (aiSummaryStatus) {
                aiSummaryStatus.textContent =
                    (data.notice ? data.notice + " " : "") +
                    "Review and click Save Personal Information to persist.";
            }
        } catch (err) {
            if (aiSummaryStatus) {
                aiSummaryStatus.textContent =
                    "Request failed. Please try again.";
            }
        } finally {
            aiGenerateSummaryBtn.disabled = false;
        }
    });
}


// ==========================================
// EDITOR UX: ZOOM, PAGE ESTIMATE, ACTIVE SECTION & STATUS
// ==========================================

const previewZoomStage =
    document.getElementById("preview-zoom-stage");

const zoomOutBtn =
    document.getElementById("zoom-out-btn");

const zoomInBtn =
    document.getElementById("zoom-in-btn");

const zoomResetBtn =
    document.getElementById("zoom-reset-btn");

const zoomLabel =
    document.getElementById("zoom-label");

const pageIndicator =
    document.getElementById("page-indicator");

const editorSaveStatus =
    document.getElementById("editor-save-status");

let currentZoom = 1;

function applyZoom() {
    if (!previewZoomStage) return;
    previewZoomStage.style.transform = "scale(" + currentZoom.toFixed(2) + ")";
    if (zoomLabel) {
        zoomLabel.textContent = Math.round(currentZoom * 100) + "%";
    }
}

function updatePageEstimate() {
    if (!resumePreviewSheet || !pageIndicator) return;
    const approxA4HeightPx = 1050;
    const totalPages = Math.max(
        1,
        Math.ceil(resumePreviewSheet.scrollHeight / approxA4HeightPx)
    );
    pageIndicator.textContent = totalPages === 1
        ? "1 A4 Page"
        : totalPages + " A4 Pages";
}

if (zoomOutBtn) {
    zoomOutBtn.addEventListener("click", function () {
        currentZoom = Math.max(0.6, currentZoom - 0.1);
        applyZoom();
    });
}

if (zoomInBtn) {
    zoomInBtn.addEventListener("click", function () {
        currentZoom = Math.min(1.2, currentZoom + 0.1);
        applyZoom();
    });
}

if (zoomResetBtn) {
    zoomResetBtn.addEventListener("click", function () {
        currentZoom = 1;
        applyZoom();
    });
}

// Highlight active section pill and card
const sectionPills = document.querySelectorAll(".section-pill-link");
const editorSections = document.querySelectorAll(".editor-section");

function setActiveSection(sectionId) {
    editorSections.forEach(function (sec) {
        sec.classList.toggle("is-active", sec.id === sectionId);
    });
    sectionPills.forEach(function (pill) {
        pill.classList.toggle(
            "is-active",
            pill.getAttribute("data-section-target") === sectionId
        );
    });
}

sectionPills.forEach(function (pill) {
    pill.addEventListener("click", function () {
        const targetId = pill.getAttribute("data-section-target");
        if (targetId) {
            setActiveSection(targetId);
        }
    });
});

editorSections.forEach(function (sec) {
    sec.addEventListener("focusin", function () {
        if (sec.id) {
            setActiveSection(sec.id);
        }
    });
});

// Mark unsaved status when editing any form input
if (editorSaveStatus) {
    document.querySelectorAll(".editor-section form input, .editor-section form textarea, .editor-section form select").forEach(function (el) {
        el.addEventListener("input", function () {
            editorSaveStatus.textContent = "Unsaved edits — click Save";
            editorSaveStatus.classList.add("is-dirty");
            updatePageEstimate();
        });
    });
}


// ==========================================
// INITIAL PREVIEW
// ==========================================

updateContactPreview();

toggleExperienceEndDate();

updateEducationPreview();

updateExperiencePreview();

updateProjectPreview();

updateSkillsPreview();

updateCertificationPreview();

updatePageEstimate();