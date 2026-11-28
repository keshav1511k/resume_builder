# ResumeCraft — Django Resume Builder

A full-stack Django web application for creating, customizing, previewing, analyzing, and exporting professional A4 resumes as PDFs.

## Features

- **Authentication & Account Management (`account`)**
  - Custom user model (`account.CustomUser`) with phone, gender, date of birth, and profile picture support.
  - 55:45 split-screen login and registration pages with live password-strength feedback and username-or-email login.
  - Default root route (`/`) opens the login page and redirects authenticated users to the resume dashboard.
  - Account Settings for updating profile details, changing passwords, and deleting accounts.

- **Resume Workspace & Live A4 Editor (`resumes`)**
  - **Dashboard** with completion statistics and **My Resumes** page with search, sorting, Grid/List toggle, and one-click resume duplication.
  - **3-Part Resume Editor**: Sticky top bar, section-jump navigation, inline Add/Edit/Delete CRUD with live DOM preview (`textContent` safe rendering), zoom controls, and A4 page count estimate.
  - Supported sections: Personal Information, Professional Summary, Education, Experience (with *Currently Working* toggle), Projects (with safe HTTP/HTTPS links), Skills (grouped by category), and Certifications.

- **Templates, Final Preview & PDF Export**
  - **5 Visual Templates**: Classic, Modern, Minimal, Professional, and Technical / Developer, selectable from the editor or the filterable **Template Gallery**.
  - **Dedicated Final Preview**: Clean printable A4 view hiding editor controls and omitting empty sections.
  - **PDF Generation**: Multi-page A4 PDF export powered by `reportlab` matching the selected template with clickable hyperlinks.

- **AI & ATS Assistant**
  - **AI Professional Summary Generator** tailored to saved resume sections and target job role (inline in the editor and in the AI & ATS Assistant).
  - **ATS Resume Analysis & Estimated Score**: Evaluates missing sections, weak action verbs, formatting checks, clarity notes, and job-description alignment with a clear non-guarantee disclaimer.
  - **Job Description Matcher**: Highlights matching skills, missing skills, relevant keywords, and suggested improvements.
  - Powered by Google Gemini (`GEMINI_API_KEY`) or OpenAI (`OPENAI_API_KEY`) on the Django backend, with a deterministic local heuristic fallback when no API key is configured.

## Tech Stack

- **Backend:** Python 3.14, Django 6.1.1
- **Database:** SQLite (development) / PostgreSQL-ready via environment variables
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **PDF Engine:** ReportLab (`reportlab==5.1.2`)
- **Images:** Pillow (`pillow==13.0.0`)

## Project Structure

```text
resume_builder/
├── README.md
├── .gitignore
└── resume/
    ├── manage.py
    ├── requirements.txt
    ├── DEPLOYMENT.md
    ├── .env.example
    ├── resume/          # Project settings, root URLs, WSGI/ASGI
    ├── account/         # CustomUser, auth views, profile & account settings
    ├── resumes/         # Resume models, forms, views, PDF generator, AI/ATS services
    ├── templates/       # Shared base layout & sidebar navigation
    ├── static/          # Global SaaS stylesheet
    └── media/           # Uploaded/default profile images
```

## Local Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/keshav1511k/resume_builder.git
   cd resume_builder
   ```

2. **Create and activate a virtual environment**
   ```bash
   python3 -m venv myenv
   source myenv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r resume/requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp resume/.env.example resume/.env
   ```
   Edit `resume/.env` for local development:
   ```env
   DJANGO_DEBUG=True
   DJANGO_SECRET_KEY=your-local-secret-key
   DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
   GEMINI_API_KEY=your-gemini-api-key
   GEMINI_MODEL=gemini-3.8-flash
   ```

5. **Run migrations and start the development server**
   ```bash
   cd resume
   python manage.py migrate
   python manage.py runserver
   ```
   Open `http://127.0.0.1:8000/` in your browser.

## Running Tests

```bash
python resume/manage.py check
python resume/manage.py test account resumes
```

## Deployment

See [resume/DEPLOYMENT.md](resume/DEPLOYMENT.md) for production environment variables, `collectstatic`, `manage.py check --deploy`, PostgreSQL configuration, and Gunicorn + Nginx HTTPS setup.
