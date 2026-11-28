from django.urls import path
from . import views


urlpatterns = [
    path(
        'dashboard/',
        views.dashboard,
        name='dashboard'
    ),

    path(
        'my-resumes/',
        views.my_resumes,
        name='my_resumes'
    ),

    path(
        'templates/',
        views.template_gallery,
        name='template_gallery'
    ),

    path(
        'create/',
        views.create_resume,
        name='create_resume'
    ),

    path(
        '<int:id>/duplicate/',
        views.duplicate_resume,
        name='duplicate_resume'
    ),

    path(
        '<int:id>/edit/',
        views.edit_resume,
        name='edit_resume'
    ),

    path(
        '<int:id>/preview/',
        views.preview_resume,
        name='preview_resume'
    ),

    path(
        '<int:id>/download/',
        views.download_resume_pdf,
        name='download_resume_pdf'
    ),

    path(
        '<int:id>/ai-assistant/',
        views.ai_assistant,
        name='ai_assistant'
    ),

    path(
        '<int:id>/ai/summary/',
        views.generate_ai_summary_api,
        name='generate_ai_summary_api'
    ),

    path(
        '<int:id>/delete/',
        views.delete_resume,
        name='delete_resume'
    ),

    path(
    '<int:id>/education/add/',
    views.add_education,
    name='add_education'
    ),

    path(
    '<int:id>/education/<int:education_id>/edit/',
    views.edit_education,
    name='edit_education'
    ),

    path(
    '<int:id>/education/<int:education_id>/delete/',
    views.delete_education,
    name='delete_education'
    ),

    path(
    '<int:id>/experience/add/',
    views.add_experience,
    name='add_experience'
    ),

    path(
    '<int:id>/experience/<int:experience_id>/edit/',
    views.edit_experience,
    name='edit_experience'
    ),

    path(
    '<int:id>/experience/<int:experience_id>/delete/',
    views.delete_experience,
    name='delete_experience'
    ),

    path(
    '<int:id>/project/add/',
    views.add_project,
    name='add_project'
    ),

    path(
    '<int:id>/project/<int:project_id>/edit/',
    views.edit_project,
    name='edit_project'
    ),

    path(
    '<int:id>/project/<int:project_id>/delete/',
    views.delete_project,
    name='delete_project'
    ),
    
    path(
    '<int:id>/skill/add/',
    views.add_skill,
    name='add_skill'
    ),

    path('<int:id>/skill/<int:skill_id>/edit/',
    views.edit_skill,
    name='edit_skill'
    ),

    path('<int:id>/skill/<int:skill_id>/delete/',
    views.delete_skill,
    name='delete_skill'
    ),

    path(
    '<int:id>/certification/add/',
    views.add_certification,
    name='add_certification'
    ),
    path(
    '<int:id>/certification/<int:certification_id>/edit/',
    views.edit_certification,
    name='edit_certification'
    ),
    path(
    '<int:id>/certification/<int:certification_id>/delete/',
    views.delete_certification,
    name='delete_certification'
    ),

    
]