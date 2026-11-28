from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.text import slugify
from django.views.decorators.http import require_POST

from .ai_services import (
    analyze_resume_ats,
    generate_professional_summary,
    match_job_description,
)
from .models import *
from .forms import *
from .pdf_generator import generate_resume_pdf, group_skills_by_category


def _get_child_or_404(model, object_id, resume):
    if not object_id or not str(object_id).isdigit():
        raise Http404
    return get_object_or_404(model, id=int(object_id), resume=resume)


def _get_resume_document_context(resume):
    skills = resume.skills.all()

    return {
        'resume': resume,
        'educations': resume.educations.all(),
        'experiences': resume.experiences.all(),
        'projects': resume.projects.all(),
        'skills': skills,
        'grouped_skills': group_skills_by_category(skills),
        'certifications': resume.certifications.all(),
    }


def _compute_resume_completion(resume):
    checks = [
        bool((resume.full_name or '').strip() and (resume.email or '').strip() and (resume.phone or '').strip()),
        bool((resume.summary or '').strip()),
        resume.educations.exists(),
        resume.experiences.exists(),
        resume.projects.exists(),
        resume.skills.exists(),
        resume.certifications.exists(),
    ]
    return round((sum(1 for item in checks if item) / len(checks)) * 100)


@login_required
def dashboard(request):

    resumes = list(
        Resume.objects.filter(
            user=request.user
        ).prefetch_related(
            'educations',
            'experiences',
            'projects',
            'skills',
            'certifications',
        ).order_by('-updated_at')
    )

    total_sections = 0
    completion_scores = []
    for item in resumes:
        item.completion_pct = _compute_resume_completion(item)
        completion_scores.append(item.completion_pct)
        total_sections += (
            item.educations.count()
            + item.experiences.count()
            + item.projects.count()
            + item.skills.count()
            + item.certifications.count()
        )

    avg_completion = round(sum(completion_scores) / len(completion_scores)) if completion_scores else 0
    templates_used = len({item.template for item in resumes})

    context = {
        'resumes': resumes[:6],
        'total_resumes': len(resumes),
        'avg_completion': avg_completion,
        'templates_used': templates_used,
        'total_sections': total_sections,
    }

    return render(
        request,
        'resumes/dashboard.html',
        context
    )


@login_required
def my_resumes(request):

    query = request.GET.get('q', '').strip()
    sort_by = request.GET.get('sort', 'updated')

    queryset = Resume.objects.filter(user=request.user).prefetch_related(
        'educations',
        'experiences',
        'projects',
        'skills',
        'certifications',
    )

    if query:
        queryset = queryset.filter(
            Q(title__icontains=query) | Q(full_name__icontains=query)
        )

    sort_map = {
        'updated': '-updated_at',
        'created': '-created_at',
        'title': 'title',
    }
    resumes = list(queryset.order_by(sort_map.get(sort_by, '-updated_at')))
    for item in resumes:
        item.completion_pct = _compute_resume_completion(item)

    return render(
        request,
        'resumes/my_resumes.html',
        {
            'resumes': resumes,
            'query': query,
            'sort_by': sort_by,
        },
    )


@login_required
@require_POST
def duplicate_resume(request, id):

    source = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    with transaction.atomic():
        clone = Resume.objects.create(
            user=request.user,
            title=f'{source.title} (Copy)'[:100],
            full_name=source.full_name,
            email=source.email,
            phone=source.phone,
            location=source.location,
            linkedin=source.linkedin,
            github=source.github,
            portfolio=source.portfolio,
            summary=source.summary,
            template=source.template,
        )

        Education.objects.bulk_create([
            Education(
                resume=clone,
                institution=edu.institution,
                degree=edu.degree,
                field_of_study=edu.field_of_study,
                start_date=edu.start_date,
                end_date=edu.end_date,
                description=edu.description,
            )
            for edu in source.educations.all()
        ])
        Experience.objects.bulk_create([
            Experience(
                resume=clone,
                company=exp.company,
                position=exp.position,
                start_date=exp.start_date,
                end_date=exp.end_date,
                currently_working=exp.currently_working,
                description=exp.description,
            )
            for exp in source.experiences.all()
        ])
        Project.objects.bulk_create([
            Project(
                resume=clone,
                title=proj.title,
                description=proj.description,
                technologies=proj.technologies,
                github_url=proj.github_url,
                live_url=proj.live_url,
            )
            for proj in source.projects.all()
        ])
        Skill.objects.bulk_create([
            Skill(
                resume=clone,
                name=skill.name,
                category=skill.category,
            )
            for skill in source.skills.all()
        ])
        Certification.objects.bulk_create([
            Certification(
                resume=clone,
                name=cert.name,
                organization=cert.organization,
                issue_date=cert.issue_date,
                credential_url=cert.credential_url,
            )
            for cert in source.certifications.all()
        ])

    messages.success(request, f'Duplicated "{source.title}".')
    return redirect('my_resumes')


@login_required
def template_gallery(request):

    resumes = Resume.objects.filter(user=request.user).order_by('-updated_at')
    valid_keys = {key for key, _ in Resume.TEMPLATE_CHOICES}
    selected_category = request.GET.get('category', 'All').strip() or 'All'
    search_query = request.GET.get('q', '').strip()

    if request.method == 'POST':
        target_resume_id = request.POST.get('resume_id')
        chosen_template = request.POST.get('template')
        if chosen_template in valid_keys and target_resume_id and str(target_resume_id).isdigit():
            resume = get_object_or_404(Resume, id=int(target_resume_id), user=request.user)
            resume.template = chosen_template
            resume.save(update_fields=['template', 'updated_at'])
            messages.success(request, f'Applied template to "{resume.title}".')
            return redirect('edit_resume', id=resume.id)

    templates = []
    for option in Resume.TEMPLATE_OPTIONS:
        if selected_category != 'All' and option['category'].lower() != selected_category.lower():
            continue
        if search_query and (
            search_query.lower() not in option['name'].lower()
            and search_query.lower() not in option['description'].lower()
        ):
            continue
        templates.append(option)

    return render(
        request,
        'resumes/template_gallery.html',
        {
            'templates': templates,
            'categories': ['All', 'Professional', 'Modern', 'Minimal', 'Creative'],
            'selected_category': selected_category,
            'search_query': search_query,
            'resumes': resumes,
        },
    )


@login_required
def create_resume(request):

    valid_keys = {key for key, _ in Resume.TEMPLATE_CHOICES}
    requested_template = request.GET.get('template', '').strip()
    initial_template = requested_template if requested_template in valid_keys else Resume.TEMPLATE_CLASSIC

    if request.method == 'POST':

        form = ResumeForm(request.POST)

        if form.is_valid():

            resume = form.save(commit=False)

            resume.user = request.user
            posted_template = request.POST.get('template', '').strip()
            if posted_template in valid_keys:
                resume.template = posted_template

            resume.save()

            return redirect('edit_resume', id=resume.id)

    else:

        form = ResumeForm()

    context = {
        'form': form,
        'initial_template': initial_template,
    }

    return render(
        request,
        'resumes/create_resume.html',
        context
    )

@login_required
def edit_resume(request, id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    form = ResumeForm(instance=resume)
    template_form = ResumeTemplateForm(instance=resume)
    education_form = EducationForm()
    experience_form = ExperienceForm()
    project_form = ProjectForm()
    skill_form = SkillForm()
    certification_form = CertificationForm()
    editing_education_id = None
    editing_experience_id = None
    editing_project_id = None
    editing_skill_id = None
    editing_certification_id = None

    if request.method == 'POST':

        action = request.POST.get('action')

        # ==========================================
        # SAVE PERSONAL INFORMATION
        # ==========================================

        if action == 'save_resume':

            form = ResumeForm(
                request.POST,
                instance=resume
            )

            if form.is_valid():

                form.save()

                return redirect(
                    'edit_resume',
                    id=resume.id
                )

        # ==========================================
        # SAVE SELECTED TEMPLATE
        # ==========================================

        elif action == 'save_template':

            template_form = ResumeTemplateForm(
                request.POST,
                instance=resume
            )

            if template_form.is_valid():

                template_form.save()

                return redirect(
                    'edit_resume',
                    id=resume.id
                )

        # ==========================================
        # ADD EDUCATION
        # ==========================================

        elif action == 'add_education':

            education_form = EducationForm(
                request.POST
            )

            if education_form.is_valid():

                education = education_form.save(commit=False)

                education.resume = resume

                education.save()

                return redirect(
                    'edit_resume',
                    id=resume.id
                )

        # ==========================================
        # EDIT EDUCATION
        # ==========================================

        elif action == 'edit_education':

            education = _get_child_or_404(
                Education,
                request.POST.get('education_id'),
                resume
            )

            education_form = EducationForm(
                request.POST,
                instance=education
            )

            if education_form.is_valid():

                education_form.save()

                return redirect(
                    'edit_resume',
                    id=resume.id
                )

            editing_education_id = education.id

        # ==========================================
        # ADD EXPERIENCE
        # ==========================================

        elif action == 'add_experience':

            experience_form = ExperienceForm(
                request.POST
            )

            if experience_form.is_valid():

                experience = experience_form.save(commit=False)

                experience.resume = resume

                experience.save()

                return redirect(
                    'edit_resume',
                    id=resume.id
                )

        # ==========================================
        # EDIT EXPERIENCE
        # ==========================================

        elif action == 'edit_experience':

            experience = _get_child_or_404(
                Experience,
                request.POST.get('experience_id'),
                resume
            )

            experience_form = ExperienceForm(
                request.POST,
                instance=experience
            )

            if experience_form.is_valid():

                experience_form.save()

                return redirect(
                    'edit_resume',
                    id=resume.id
                )

            editing_experience_id = experience.id

        # ==========================================
        # ADD PROJECT
        # ==========================================

        elif action == 'add_project':

            project_form = ProjectForm(
                request.POST
            )

            if project_form.is_valid():

                project = project_form.save(commit=False)

                project.resume = resume

                project.save()

                return redirect(
                    'edit_resume',
                    id=resume.id
                )

        # ==========================================
        # EDIT PROJECT
        # ==========================================

        elif action == 'edit_project':

            project = _get_child_or_404(
                Project,
                request.POST.get('project_id'),
                resume
            )

            project_form = ProjectForm(
                request.POST,
                instance=project
            )

            if project_form.is_valid():

                project_form.save()

                return redirect(
                    'edit_resume',
                    id=resume.id
                )

            editing_project_id = project.id

        # ==========================================
        # ADD SKILL
        # ==========================================

        elif action == 'add_skill':

            skill_form = SkillForm(
                request.POST
            )

            if skill_form.is_valid():

                skill = skill_form.save(commit=False)

                skill.resume = resume

                skill.save()

                return redirect(
                    'edit_resume',
                    id=resume.id
                )

        # ==========================================
        # EDIT SKILL
        # ==========================================

        elif action == 'edit_skill':

            skill = _get_child_or_404(
                Skill,
                request.POST.get('skill_id'),
                resume
            )

            skill_form = SkillForm(
                request.POST,
                instance=skill
            )

            if skill_form.is_valid():

                skill_form.save()

                return redirect(
                    'edit_resume',
                    id=resume.id
                )

            editing_skill_id = skill.id

        # ==========================================
        # ADD CERTIFICATION
        # ==========================================

        elif action == 'add_certification':

            certification_form = CertificationForm(
                request.POST
            )

            if certification_form.is_valid():

                certification = certification_form.save(commit=False)

                certification.resume = resume

                certification.save()

                return redirect(
                    'edit_resume',
                    id=resume.id
                )

        # ==========================================
        # EDIT CERTIFICATION
        # ==========================================

        elif action == 'edit_certification':

            certification = _get_child_or_404(
                Certification,
                request.POST.get('certification_id'),
                resume
            )

            certification_form = CertificationForm(
                request.POST,
                instance=certification
            )

            if certification_form.is_valid():

                certification_form.save()

                return redirect(
                    'edit_resume',
                    id=resume.id
                )

            editing_certification_id = certification.id

    # ==========================================
    # GET RESUME DATA & CONTEXT
    # ==========================================

    context = {

        **_get_resume_document_context(resume),

        'form': form,

        'template_form': template_form,

        'template_options': Resume.TEMPLATE_OPTIONS,

        'education_form': education_form,

        'experience_form': experience_form,

        'project_form': project_form,

        'skill_form': skill_form,

        'certification_form': certification_form,

        'editing_education_id': editing_education_id,

        'editing_experience_id': editing_experience_id,

        'editing_project_id': editing_project_id,

        'editing_skill_id': editing_skill_id,

        'editing_certification_id': editing_certification_id,

    }

    return render(
        request,
        'resumes/edit_resume.html',
        context
    )


@login_required
def preview_resume(request, id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    context = _get_resume_document_context(resume)

    return render(
        request,
        'resumes/preview_resume.html',
        context
    )


@login_required
def download_resume_pdf(request, id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    pdf_bytes = generate_resume_pdf(resume)
    safe_filename = slugify(resume.title) or f'resume-{resume.id}'

    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{safe_filename}.pdf"'
    return response


@login_required
def ai_assistant(request, id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    summary_form = AISummaryForm()
    ats_form = ATSAnalysisForm()
    job_match_form = JobMatchForm()

    summary_result = None
    ats_result = None
    job_match_result = None
    summary_applied = False

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'generate_summary':
            summary_form = AISummaryForm(request.POST)
            if summary_form.is_valid():
                summary_result = generate_professional_summary(
                    resume,
                    summary_form.cleaned_data.get('target_role', ''),
                )

        elif action == 'apply_summary':
            generated_summary = (request.POST.get('generated_summary') or '').strip()
            if generated_summary and len(generated_summary) <= 5000:
                resume.summary = generated_summary
                resume.save(update_fields=['summary', 'updated_at'])
                summary_applied = True
                summary_result = {
                    'summary': generated_summary,
                    'source': 'saved',
                    'notice': 'Summary saved to your resume.',
                }

        elif action == 'analyze_ats':
            ats_form = ATSAnalysisForm(request.POST)
            if ats_form.is_valid():
                ats_result = analyze_resume_ats(
                    resume,
                    ats_form.cleaned_data.get('job_description', ''),
                )

        elif action == 'match_job':
            job_match_form = JobMatchForm(request.POST)
            if job_match_form.is_valid():
                job_match_result = match_job_description(
                    resume,
                    job_match_form.cleaned_data['job_description'],
                )

    context = {
        'resume': resume,
        'summary_form': summary_form,
        'ats_form': ats_form,
        'job_match_form': job_match_form,
        'summary_result': summary_result,
        'ats_result': ats_result,
        'job_match_result': job_match_result,
        'summary_applied': summary_applied,
    }

    return render(
        request,
        'resumes/ai_assistant.html',
        context
    )


@login_required
@require_POST
def generate_ai_summary_api(request, id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    form = AISummaryForm(request.POST)
    if not form.is_valid():
        return JsonResponse(
            {'error': 'Please enter a valid target role (120 characters max).'},
            status=400,
        )

    result = generate_professional_summary(
        resume,
        form.cleaned_data.get('target_role', ''),
    )
    return JsonResponse(result)

@login_required
def delete_resume(request, id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    if request.method == 'POST':

        resume.delete()

        return redirect('dashboard')

    context = {
        'resume': resume
    }

    return render(
        request,
        'resumes/delete_resume.html',
        context
    )

@login_required
def add_education(request, id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    if request.method == 'POST':

        form = EducationForm(request.POST)

        if form.is_valid():

            education = form.save(commit=False)

            education.resume = resume

            education.save()

            return redirect(
                'edit_resume',
                id=resume.id
            )

    else:

        form = EducationForm()

    context = {
        'form': form,
        'resume': resume
    }

    return render(
        request,
        'resumes/add_education.html',
        context
    )

@login_required
def edit_education(request, id, education_id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    education = get_object_or_404(
        Education,
        id=education_id,
        resume=resume
    )

    if request.method == 'POST':

        form = EducationForm(
            request.POST,
            instance=education
        )

        if form.is_valid():

            form.save()

            return redirect(
                'edit_resume',
                id=resume.id
            )

    else:

        form = EducationForm(
            instance=education
        )

    context = {
        'form': form,
        'resume': resume,
        'education': education
    }

    return render(
        request,
        'resumes/edit_education.html',
        context
    )

@login_required
def delete_education(request, id, education_id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    education = get_object_or_404(
        Education,
        id=education_id,
        resume=resume
    )

    if request.method == 'POST':

        education.delete()

        return redirect(
            'edit_resume',
            id=resume.id
        )

    context = {
        'resume': resume,
        'education': education
    }

    return render(
        request,
        'resumes/delete_education.html',
        context
    )

@login_required
def add_experience(request, id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    if request.method == 'POST':

        form = ExperienceForm(request.POST)

        if form.is_valid():

            experience = form.save(commit=False)

            experience.resume = resume

            experience.save()

            return redirect(
                'edit_resume',
                id=resume.id
            )

    else:

        form = ExperienceForm()

    context = {
        'form': form,
        'resume': resume
    }

    return render(
        request,
        'resumes/add_experience.html',
        context
    )

@login_required
def edit_experience(request, id, experience_id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    experience = get_object_or_404(
        Experience,
        id=experience_id,
        resume=resume
    )

    if request.method == 'POST':

        form = ExperienceForm(
            request.POST,
            instance=experience
        )

        if form.is_valid():

            form.save()

            return redirect(
                'edit_resume',
                id=resume.id
            )

    else:

        form = ExperienceForm(
            instance=experience
        )

    context = {
        'form': form,
        'resume': resume,
        'experience': experience
    }

    return render(
        request,
        'resumes/edit_experience.html',
        context
    )

@login_required
def delete_experience(request, id, experience_id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    experience = get_object_or_404(
        Experience,
        id=experience_id,
        resume=resume
    )

    if request.method == 'POST':

        experience.delete()

        return redirect(
            'edit_resume',
            id=resume.id
        )

    context = {
        'resume': resume,
        'experience': experience
    }

    return render(
        request,
        'resumes/delete_experience.html',
        context
    )

@login_required
def add_project(request, id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    if request.method == 'POST':

        form = ProjectForm(request.POST)

        if form.is_valid():

            project = form.save(commit=False)

            project.resume = resume

            project.save()

            return redirect(
                'edit_resume',
                id=resume.id
            )

    else:

        form = ProjectForm()

    context = {
        'form': form,
        'resume': resume
    }

    return render(
        request,
        'resumes/add_project.html',
        context
    )

@login_required
def edit_project(request, id, project_id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    project = get_object_or_404(
        Project,
        id=project_id,
        resume=resume
    )

    if request.method == 'POST':

        form = ProjectForm(
            request.POST,
            instance=project
        )

        if form.is_valid():

            form.save()

            return redirect(
                'edit_resume',
                id=resume.id
            )

    else:

        form = ProjectForm(
            instance=project
        )

    context = {
        'form': form,
        'resume': resume,
        'project': project
    }

    return render(
        request,
        'resumes/edit_project.html',
        context
    )

@login_required
def delete_project(request, id, project_id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    project = get_object_or_404(
        Project,
        id=project_id,
        resume=resume
    )

    if request.method == 'POST':

        project.delete()

        return redirect(
            'edit_resume',
            id=resume.id
        )

    context = {
        'resume': resume,
        'project': project
    }

    return render(
        request,
        'resumes/delete_project.html',
        context
    )

@login_required
def add_skill(request, id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    if request.method == 'POST':

        form = SkillForm(request.POST)

        if form.is_valid():

            skill = form.save(commit=False)

            skill.resume = resume

            skill.save()

            return redirect(
                'edit_resume',
                id=resume.id
            )

    else:

        form = SkillForm()

    context = {
        'form': form,
        'resume': resume
    }

    return render(
        request,
        'resumes/add_skill.html',
        context
    )


@login_required
def edit_skill(request, id, skill_id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    skill = get_object_or_404(
        Skill,
        id=skill_id,
        resume=resume
    )

    if request.method == 'POST':

        form = SkillForm(
            request.POST,
            instance=skill
        )

        if form.is_valid():

            form.save()

            return redirect(
                'edit_resume',
                id=resume.id
            )

    else:

        form = SkillForm(
            instance=skill
        )

    context = {
        'form': form,
        'resume': resume,
        'skill': skill
    }

    return render(
        request,
        'resumes/edit_skill.html',
        context
    )


@login_required
def delete_skill(request, id, skill_id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    skill = get_object_or_404(
        Skill,
        id=skill_id,
        resume=resume
    )

    if request.method == 'POST':

        skill.delete()

        return redirect(
            'edit_resume',
            id=resume.id
        )

    context = {
        'resume': resume,
        'skill': skill
    }

    return render(
        request,
        'resumes/delete_skill.html',
        context
    )

# =========================================================
# CERTIFICATION
# =========================================================

@login_required
def add_certification(request, id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    if request.method == 'POST':

        form = CertificationForm(request.POST)

        if form.is_valid():

            certification = form.save(commit=False)

            certification.resume = resume

            certification.save()

            return redirect(
                'edit_resume',
                id=resume.id
            )

    else:

        form = CertificationForm()

    context = {
        'form': form,
        'resume': resume
    }

    return render(
        request,
        'resumes/add_certification.html',
        context
    )


@login_required
def edit_certification(request, id, certification_id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    certification = get_object_or_404(
        Certification,
        id=certification_id,
        resume=resume
    )

    if request.method == 'POST':

        form = CertificationForm(
            request.POST,
            instance=certification
        )

        if form.is_valid():

            form.save()

            return redirect(
                'edit_resume',
                id=resume.id
            )

    else:

        form = CertificationForm(
            instance=certification
        )

    context = {
        'form': form,
        'resume': resume,
        'certification': certification
    }

    return render(
        request,
        'resumes/edit_certification.html',
        context
    )


@login_required
def delete_certification(request, id, certification_id):

    resume = get_object_or_404(
        Resume,
        id=id,
        user=request.user
    )

    certification = get_object_or_404(
        Certification,
        id=certification_id,
        resume=resume
    )

    if request.method == 'POST':

        certification.delete()

        return redirect(
            'edit_resume',
            id=resume.id
        )

    context = {
        'resume': resume,
        'certification': certification
    }

    return render(
        request,
        'resumes/delete_certification.html',
        context
    )