from datetime import date
import json
from unittest.mock import MagicMock, patch

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import Client, TestCase
from django.urls import reverse

from .models import Certification, Education, Experience, Project, Resume, Skill


User = get_user_model()


class EducationAndExperienceCRUDTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='alice',
            password='password123',
            phone='1234567890',
            gender='Female',
        )
        self.other_user = User.objects.create_user(
            username='bob',
            password='password123',
            phone='0987654321',
            gender='Male',
        )
        self.resume = Resume.objects.create(
            user=self.user,
            title='Backend Developer Resume',
            full_name='Alice Smith',
            email='alice@example.com',
            phone='1234567890',
            location='Bengaluru',
            summary='Python and Django developer.',
        )
        self.edit_url = reverse('edit_resume', args=[self.resume.id])
        self.client.force_login(self.user)

    def test_save_resume_personal_info_persists(self):
        response = self.client.post(
            self.edit_url,
            {
                'action': 'save_resume',
                'title': 'Updated Resume Title',
                'full_name': 'Alice Johnson',
                'email': 'alice.j@example.com',
                'phone': '5551234',
                'location': 'Pune',
                'linkedin': 'https://linkedin.com/in/alice',
                'github': 'https://github.com/alice',
                'portfolio': 'https://alice.dev',
                'summary': 'Updated summary',
            },
        )
        self.assertRedirects(response, self.edit_url)
        self.resume.refresh_from_db()
        self.assertEqual(self.resume.title, 'Updated Resume Title')
        self.assertEqual(self.resume.location, 'Pune')

    def test_add_multiple_educations_via_editor_persists(self):
        resp1 = self.client.post(
            self.edit_url,
            {
                'action': 'add_education',
                'degree': 'B.Tech',
                'institution': 'IIT Delhi',
                'field_of_study': 'Computer Science',
                'start_date': '2020-08-01',
                'end_date': '2024-05-01',
                'description': 'First class with distinction',
            },
        )
        self.assertRedirects(resp1, self.edit_url)

        resp2 = self.client.post(
            self.edit_url,
            {
                'action': 'add_education',
                'degree': 'M.Tech',
                'institution': 'IISc',
                'field_of_study': 'AI',
                'start_date': '2024-08-01',
                'end_date': '',
                'description': '',
            },
        )
        self.assertRedirects(resp2, self.edit_url)

        educations = Education.objects.filter(resume=self.resume).order_by('id')
        self.assertEqual(educations.count(), 2)
        self.assertEqual(educations[0].degree, 'B.Tech')
        self.assertIsNone(educations[1].end_date)

        page = self.client.get(self.edit_url)
        self.assertContains(page, 'B.Tech')
        self.assertContains(page, 'IIT Delhi')
        self.assertContains(page, 'Aug 2024')
        self.assertContains(page, 'Present')

    def test_edit_education_inline_updates_without_duplicates(self):
        edu = Education.objects.create(
            resume=self.resume,
            institution='Old University',
            degree='B.Sc',
            field_of_study='Math',
            start_date=date(2019, 8, 1),
            end_date=date(2022, 6, 1),
            description='Old description',
        )

        response = self.client.post(
            self.edit_url,
            {
                'action': 'edit_education',
                'education_id': edu.id,
                'degree': 'B.Sc Honours',
                'institution': 'New University',
                'field_of_study': 'Applied Math',
                'start_date': '2019-08-01',
                'end_date': '2022-07-01',
                'description': 'Updated description',
            },
        )
        self.assertRedirects(response, self.edit_url)
        self.assertEqual(Education.objects.filter(resume=self.resume).count(), 1)
        edu.refresh_from_db()
        self.assertEqual(edu.degree, 'B.Sc Honours')
        self.assertEqual(edu.institution, 'New University')
        self.assertEqual(edu.field_of_study, 'Applied Math')
        self.assertEqual(edu.description, 'Updated description')

    def test_invalid_education_submission_preserves_errors_and_mode(self):
        edu = Education.objects.create(
            resume=self.resume,
            institution='Uni',
            degree='B.Tech',
            start_date=date(2020, 8, 1),
        )
        response = self.client.post(
            self.edit_url,
            {
                'action': 'edit_education',
                'education_id': edu.id,
                'degree': 'B.Tech',
                'institution': 'Uni',
                'start_date': '2023-08-01',
                'end_date': '2021-05-01',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'End date cannot be earlier than start date.')
        self.assertContains(response, 'Update Education')
        edu.refresh_from_db()
        self.assertEqual(edu.start_date, date(2020, 8, 1))

    def test_delete_education_confirmation_and_removal(self):
        edu = Education.objects.create(
            resume=self.resume,
            institution='Delete Uni',
            degree='Diploma',
            start_date=date(2018, 1, 1),
        )
        delete_url = reverse('delete_education', args=[self.resume.id, edu.id])

        confirm_page = self.client.get(delete_url)
        self.assertEqual(confirm_page.status_code, 200)
        self.assertTrue(Education.objects.filter(id=edu.id).exists())

        post_resp = self.client.post(delete_url)
        self.assertRedirects(post_resp, self.edit_url)
        self.assertFalse(Education.objects.filter(id=edu.id).exists())

    def test_add_experience_with_currently_working_clears_end_date(self):
        response = self.client.post(
            self.edit_url,
            {
                'action': 'add_experience',
                'position': 'Backend Engineer',
                'company': 'Acme Corp',
                'start_date': '2023-01-15',
                'end_date': '2025-01-15',
                'currently_working': 'on',
                'description': 'Built Django APIs.',
            },
        )
        self.assertRedirects(response, self.edit_url)

        exp = Experience.objects.get(resume=self.resume)
        self.assertEqual(exp.position, 'Backend Engineer')
        self.assertTrue(exp.currently_working)
        self.assertIsNone(exp.end_date)

        page = self.client.get(self.edit_url)
        self.assertContains(page, 'Backend Engineer')
        self.assertContains(page, 'Acme Corp')
        self.assertContains(page, 'Jan 2023')
        self.assertContains(page, 'Present')

    def test_edit_experience_inline_updates_without_duplicates(self):
        exp = Experience.objects.create(
            resume=self.resume,
            company='StartUp',
            position='Intern',
            start_date=date(2022, 5, 1),
            currently_working=True,
            description='Initial work',
        )

        response = self.client.post(
            self.edit_url,
            {
                'action': 'edit_experience',
                'experience_id': exp.id,
                'company': 'StartUp Inc',
                'position': 'Junior Developer',
                'start_date': '2022-05-01',
                'end_date': '2023-05-01',
                'description': 'Promoted to full time',
            },
        )
        self.assertRedirects(response, self.edit_url)
        self.assertEqual(Experience.objects.filter(resume=self.resume).count(), 1)
        exp.refresh_from_db()
        self.assertEqual(exp.position, 'Junior Developer')
        self.assertEqual(exp.company, 'StartUp Inc')
        self.assertFalse(exp.currently_working)
        self.assertEqual(exp.end_date, date(2023, 5, 1))

    def test_invalid_experience_date_range_shows_error(self):
        response = self.client.post(
            self.edit_url,
            {
                'action': 'add_experience',
                'position': 'Developer',
                'company': 'Corp',
                'start_date': '2024-05-01',
                'end_date': '2023-05-01',
                'description': 'Invalid dates',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'End date cannot be earlier than start date.')
        self.assertEqual(Experience.objects.filter(resume=self.resume).count(), 0)

    def test_delete_experience_confirmation_and_removal(self):
        exp = Experience.objects.create(
            resume=self.resume,
            company='Temp Corp',
            position='Contractor',
            start_date=date(2021, 1, 1),
            description='Short project',
        )
        delete_url = reverse('delete_experience', args=[self.resume.id, exp.id])

        confirm_page = self.client.get(delete_url)
        self.assertEqual(confirm_page.status_code, 200)
        self.assertTrue(Experience.objects.filter(id=exp.id).exists())

        post_resp = self.client.post(delete_url)
        self.assertRedirects(post_resp, self.edit_url)
        self.assertFalse(Experience.objects.filter(id=exp.id).exists())

    def test_other_user_cannot_modify_or_delete_education_or_experience(self):
        edu = Education.objects.create(
            resume=self.resume,
            institution='Secret Uni',
            degree='PhD',
            start_date=date(2020, 1, 1),
        )
        exp = Experience.objects.create(
            resume=self.resume,
            company='Secret Corp',
            position='Lead',
            start_date=date(2021, 1, 1),
            description='Confidential',
        )

        self.client.force_login(self.other_user)

        self.assertEqual(self.client.get(self.edit_url).status_code, 404)
        self.assertEqual(
            self.client.post(
                self.edit_url,
                {
                    'action': 'edit_education',
                    'education_id': edu.id,
                    'degree': 'Hacked',
                    'institution': 'Hacked',
                    'start_date': '2020-01-01',
                },
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(
                reverse('delete_education', args=[self.resume.id, edu.id])
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(
                reverse('delete_experience', args=[self.resume.id, exp.id])
            ).status_code,
            404,
        )
        self.assertTrue(Education.objects.filter(id=edu.id).exists())
        self.assertTrue(Experience.objects.filter(id=exp.id).exists())


class ProjectCRUDTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='alice_proj',
            password='password123',
            phone='1234567890',
            gender='Female',
        )
        self.other_user = User.objects.create_user(
            username='bob_proj',
            password='password123',
            phone='0987654321',
            gender='Male',
        )
        self.resume = Resume.objects.create(
            user=self.user,
            title='Full-Stack Resume',
            full_name='Alice Smith',
            email='alice@example.com',
            phone='1234567890',
        )
        self.edit_url = reverse('edit_resume', args=[self.resume.id])
        self.client.force_login(self.user)

    def test_add_multiple_projects_via_editor_persists_and_renders_links(self):
        resp1 = self.client.post(
            self.edit_url,
            {
                'action': 'add_project',
                'title': 'Resume Builder',
                'description': 'Developed a resume-building platform using Django.',
                'technologies': 'Python, Django, HTML, CSS, JavaScript',
                'github_url': 'https://github.com/alice/resume-builder',
                'live_url': 'https://resume.alice.dev',
            },
        )
        self.assertRedirects(resp1, self.edit_url)

        resp2 = self.client.post(
            self.edit_url,
            {
                'action': 'add_project',
                'title': 'CLI Task Tracker',
                'description': 'Fast terminal task manager.',
                'technologies': 'Python',
                'github_url': '',
                'live_url': '',
            },
        )
        self.assertRedirects(resp2, self.edit_url)

        projects = Project.objects.filter(resume=self.resume).order_by('id')
        self.assertEqual(projects.count(), 2)
        self.assertEqual(projects[0].title, 'Resume Builder')
        self.assertEqual(projects[0].technologies, 'Python, Django, HTML, CSS, JavaScript')

        page = self.client.get(self.edit_url)
        self.assertContains(page, 'Resume Builder')
        self.assertContains(page, 'Python, Django, HTML, CSS, JavaScript')
        self.assertContains(page, 'View Code')
        self.assertContains(page, 'View Project')
        self.assertContains(page, 'CLI Task Tracker')

    def test_edit_project_inline_updates_without_duplicates(self):
        project = Project.objects.create(
            resume=self.resume,
            title='Old Project',
            description='Old description',
            technologies='Flask',
            github_url='https://github.com/alice/old',
        )

        response = self.client.post(
            self.edit_url,
            {
                'action': 'edit_project',
                'project_id': project.id,
                'title': 'New Project',
                'description': 'Updated description',
                'technologies': 'Django, PostgreSQL',
                'github_url': 'https://github.com/alice/new',
                'live_url': 'https://new.alice.dev',
            },
        )
        self.assertRedirects(response, self.edit_url)
        self.assertEqual(Project.objects.filter(resume=self.resume).count(), 1)
        project.refresh_from_db()
        self.assertEqual(project.title, 'New Project')
        self.assertEqual(project.technologies, 'Django, PostgreSQL')
        self.assertEqual(project.live_url, 'https://new.alice.dev')

    def test_invalid_project_url_rejected_and_preserves_edit_mode(self):
        project = Project.objects.create(
            resume=self.resume,
            title='Safe Project',
            description='Valid description',
        )

        response = self.client.post(
            self.edit_url,
            {
                'action': 'edit_project',
                'project_id': project.id,
                'title': 'Safe Project',
                'description': 'Valid description',
                'github_url': 'javascript:alert(1)',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Update Project')
        self.assertContains(response, 'Enter a valid URL.')
        project.refresh_from_db()
        self.assertEqual(project.github_url, '')

    def test_delete_project_confirmation_and_removal(self):
        project = Project.objects.create(
            resume=self.resume,
            title='Temp Project',
            description='To be removed',
        )
        delete_url = reverse('delete_project', args=[self.resume.id, project.id])

        confirm_page = self.client.get(delete_url)
        self.assertEqual(confirm_page.status_code, 200)
        self.assertTrue(Project.objects.filter(id=project.id).exists())

        post_resp = self.client.post(delete_url)
        self.assertRedirects(post_resp, self.edit_url)
        self.assertFalse(Project.objects.filter(id=project.id).exists())

    def test_other_user_cannot_modify_or_delete_project(self):
        project = Project.objects.create(
            resume=self.resume,
            title='Private Project',
            description='Secret details',
        )

        self.client.force_login(self.other_user)

        self.assertEqual(
            self.client.post(
                self.edit_url,
                {
                    'action': 'edit_project',
                    'project_id': project.id,
                    'title': 'Hacked',
                    'description': 'Hacked',
                },
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(
                reverse('delete_project', args=[self.resume.id, project.id])
            ).status_code,
            404,
        )
        self.assertTrue(Project.objects.filter(id=project.id).exists())


class SkillCRUDTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='alice_skill',
            password='password123',
            phone='1234567890',
            gender='Female',
        )
        self.other_user = User.objects.create_user(
            username='bob_skill',
            password='password123',
            phone='0987654321',
            gender='Male',
        )
        self.resume = Resume.objects.create(
            user=self.user,
            title='Skills Resume',
            full_name='Alice Smith',
            email='alice@example.com',
            phone='1234567890',
        )
        self.edit_url = reverse('edit_resume', args=[self.resume.id])
        self.client.force_login(self.user)

    def test_add_multiple_skills_grouped_by_category(self):
        for name, category in [
            ('Python', 'Programming Languages'),
            ('JavaScript', 'Programming Languages'),
            ('Django', 'Frameworks'),
            ('Communication', ''),
        ]:
            resp = self.client.post(
                self.edit_url,
                {
                    'action': 'add_skill',
                    'name': name,
                    'category': category,
                },
            )
            self.assertRedirects(resp, self.edit_url)

        self.assertEqual(Skill.objects.filter(resume=self.resume).count(), 4)
        page = self.client.get(self.edit_url)
        self.assertContains(page, 'Programming Languages:')
        self.assertContains(page, 'Python, JavaScript')
        self.assertContains(page, 'Frameworks:')
        self.assertContains(page, 'Django')
        self.assertContains(page, 'Other:')
        self.assertContains(page, 'Communication')

    def test_edit_skill_inline_updates_without_duplicates(self):
        skill = Skill.objects.create(
            resume=self.resume,
            name='Postgres',
            category='Databases',
        )

        response = self.client.post(
            self.edit_url,
            {
                'action': 'edit_skill',
                'skill_id': skill.id,
                'name': 'PostgreSQL',
                'category': 'Databases',
            },
        )
        self.assertRedirects(response, self.edit_url)
        self.assertEqual(Skill.objects.filter(resume=self.resume).count(), 1)
        skill.refresh_from_db()
        self.assertEqual(skill.name, 'PostgreSQL')

    def test_invalid_skill_submission_preserves_edit_mode(self):
        skill = Skill.objects.create(
            resume=self.resume,
            name='Docker',
            category='Tools',
        )

        response = self.client.post(
            self.edit_url,
            {
                'action': 'edit_skill',
                'skill_id': skill.id,
                'name': '',
                'category': 'Tools',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Update Skill')
        self.assertContains(response, 'This field is required.')
        skill.refresh_from_db()
        self.assertEqual(skill.name, 'Docker')

    def test_delete_skill_confirmation_and_removal(self):
        skill = Skill.objects.create(
            resume=self.resume,
            name='Git',
            category='Tools',
        )
        delete_url = reverse('delete_skill', args=[self.resume.id, skill.id])

        confirm_page = self.client.get(delete_url)
        self.assertEqual(confirm_page.status_code, 200)
        self.assertTrue(Skill.objects.filter(id=skill.id).exists())

        post_resp = self.client.post(delete_url)
        self.assertRedirects(post_resp, self.edit_url)
        self.assertFalse(Skill.objects.filter(id=skill.id).exists())

    def test_other_user_cannot_modify_or_delete_skill(self):
        skill = Skill.objects.create(
            resume=self.resume,
            name='Kubernetes',
            category='Tools',
        )

        self.client.force_login(self.other_user)

        self.assertEqual(
            self.client.post(
                self.edit_url,
                {
                    'action': 'edit_skill',
                    'skill_id': skill.id,
                    'name': 'Hacked',
                    'category': 'Tools',
                },
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(
                reverse('delete_skill', args=[self.resume.id, skill.id])
            ).status_code,
            404,
        )
        self.assertTrue(Skill.objects.filter(id=skill.id).exists())


class CertificationCRUDTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='alice_cert',
            password='password123',
            phone='1234567890',
            gender='Female',
        )
        self.other_user = User.objects.create_user(
            username='bob_cert',
            password='password123',
            phone='0987654321',
            gender='Male',
        )
        self.resume = Resume.objects.create(
            user=self.user,
            title='Certifications Resume',
            full_name='Alice Smith',
            email='alice@example.com',
            phone='1234567890',
        )
        self.edit_url = reverse('edit_resume', args=[self.resume.id])
        self.client.force_login(self.user)

    def test_add_multiple_certifications_persists_and_renders(self):
        resp1 = self.client.post(
            self.edit_url,
            {
                'action': 'add_certification',
                'name': 'Python Programming',
                'organization': 'Coursera',
                'issue_date': '2026-01-15',
                'credential_url': 'https://coursera.org/verify/123',
            },
        )
        self.assertRedirects(resp1, self.edit_url)

        resp2 = self.client.post(
            self.edit_url,
            {
                'action': 'add_certification',
                'name': 'AWS Cloud Practitioner',
                'organization': 'Amazon Web Services',
                'issue_date': '',
                'credential_url': '',
            },
        )
        self.assertRedirects(resp2, self.edit_url)

        certs = Certification.objects.filter(resume=self.resume).order_by('id')
        self.assertEqual(certs.count(), 2)
        self.assertIsNone(certs[1].issue_date)

        page = self.client.get(self.edit_url)
        self.assertContains(page, 'Python Programming')
        self.assertContains(page, 'Coursera')
        self.assertContains(page, 'Jan 2026')
        self.assertContains(page, 'View Certificate')
        self.assertContains(page, 'AWS Cloud Practitioner')

    def test_edit_certification_inline_updates_without_duplicates(self):
        cert = Certification.objects.create(
            resume=self.resume,
            name='Old Cert',
            organization='Old Org',
        )

        response = self.client.post(
            self.edit_url,
            {
                'action': 'edit_certification',
                'certification_id': cert.id,
                'name': 'Updated Cert',
                'organization': 'New Org',
                'issue_date': '2025-11-01',
                'credential_url': 'https://example.com/cert/456',
            },
        )
        self.assertRedirects(response, self.edit_url)
        self.assertEqual(Certification.objects.filter(resume=self.resume).count(), 1)
        cert.refresh_from_db()
        self.assertEqual(cert.name, 'Updated Cert')
        self.assertEqual(cert.organization, 'New Org')
        self.assertEqual(cert.issue_date, date(2025, 11, 1))
        self.assertEqual(cert.credential_url, 'https://example.com/cert/456')

    def test_invalid_certification_url_rejected_and_preserves_edit_mode(self):
        cert = Certification.objects.create(
            resume=self.resume,
            name='Django Cert',
            organization='DSF',
        )

        response = self.client.post(
            self.edit_url,
            {
                'action': 'edit_certification',
                'certification_id': cert.id,
                'name': 'Django Cert',
                'organization': 'DSF',
                'credential_url': 'javascript:alert(1)',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Update Certification')
        self.assertContains(response, 'Enter a valid URL.')
        cert.refresh_from_db()
        self.assertEqual(cert.credential_url, '')

    def test_delete_certification_confirmation_and_removal(self):
        cert = Certification.objects.create(
            resume=self.resume,
            name='Temp Cert',
            organization='Temp Org',
        )
        delete_url = reverse('delete_certification', args=[self.resume.id, cert.id])

        confirm_page = self.client.get(delete_url)
        self.assertEqual(confirm_page.status_code, 200)
        self.assertTrue(Certification.objects.filter(id=cert.id).exists())

        post_resp = self.client.post(delete_url)
        self.assertRedirects(post_resp, self.edit_url)
        self.assertFalse(Certification.objects.filter(id=cert.id).exists())

    def test_other_user_cannot_modify_or_delete_certification(self):
        cert = Certification.objects.create(
            resume=self.resume,
            name='Private Cert',
            organization='Secret Org',
        )

        self.client.force_login(self.other_user)

        self.assertEqual(
            self.client.post(
                self.edit_url,
                {
                    'action': 'edit_certification',
                    'certification_id': cert.id,
                    'name': 'Hacked',
                    'organization': 'Hacked',
                },
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(
                reverse('delete_certification', args=[self.resume.id, cert.id])
            ).status_code,
            404,
        )
        self.assertTrue(Certification.objects.filter(id=cert.id).exists())


class ResumeTemplateTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='alice_tpl',
            password='password123',
            phone='1234567890',
            gender='Female',
        )
        self.other_user = User.objects.create_user(
            username='bob_tpl',
            password='password123',
            phone='0987654321',
            gender='Male',
        )
        self.resume = Resume.objects.create(
            user=self.user,
            title='Template Test Resume',
            full_name='Alice Smith',
            email='alice@example.com',
            phone='1234567890',
            summary='Experienced software engineer.',
        )
        Education.objects.create(
            resume=self.resume,
            institution='State University',
            degree='B.S. Computer Science',
            start_date=date(2019, 9, 1),
        )
        self.edit_url = reverse('edit_resume', args=[self.resume.id])
        self.client.force_login(self.user)

    def test_editor_displays_all_five_template_previews(self):
        response = self.client.get(self.edit_url)
        self.assertEqual(response.status_code, 200)
        for key, label in Resume.TEMPLATE_CHOICES:
            self.assertContains(response, f'data-template-card="{key}"')
            self.assertContains(response, label)
        self.assertContains(response, 'class="resume-preview template-classic"')

    def test_select_and_persist_all_templates_preserving_resume_data(self):
        for key, label in Resume.TEMPLATE_CHOICES:
            post_resp = self.client.post(
                self.edit_url,
                {
                    'action': 'save_template',
                    'template': key,
                },
            )
            self.assertRedirects(post_resp, self.edit_url)
            self.resume.refresh_from_db()
            self.assertEqual(self.resume.template, key)

            page = self.client.get(self.edit_url)
            self.assertContains(page, f'class="resume-preview template-{key}"')
            self.assertContains(page, f'Template: {label}')
            self.assertContains(page, 'B.S. Computer Science')
            self.assertContains(page, 'Experienced software engineer.')

    def test_invalid_template_choice_is_rejected(self):
        response = self.client.post(
            self.edit_url,
            {
                'action': 'save_template',
                'template': 'unknown_theme',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.resume.refresh_from_db()
        self.assertEqual(self.resume.template, Resume.TEMPLATE_CLASSIC)

    def test_saving_personal_info_preserves_selected_template(self):
        self.resume.template = Resume.TEMPLATE_TECHNICAL
        self.resume.save()

        response = self.client.post(
            self.edit_url,
            {
                'action': 'save_resume',
                'title': 'Updated Title',
                'full_name': 'Alice Smith',
                'email': 'alice@example.com',
                'phone': '1234567890',
                'summary': 'Updated summary',
            },
        )
        self.assertRedirects(response, self.edit_url)
        self.resume.refresh_from_db()
        self.assertEqual(self.resume.template, Resume.TEMPLATE_TECHNICAL)

    def test_other_user_cannot_change_template(self):
        self.client.force_login(self.other_user)
        response = self.client.post(
            self.edit_url,
            {
                'action': 'save_template',
                'template': Resume.TEMPLATE_MODERN,
            },
        )
        self.assertEqual(response.status_code, 404)
        self.resume.refresh_from_db()
        self.assertEqual(self.resume.template, Resume.TEMPLATE_CLASSIC)


class FinalResumePreviewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='alice_preview',
            password='password123',
            phone='1234567890',
            gender='Female',
        )
        self.other_user = User.objects.create_user(
            username='bob_preview',
            password='password123',
            phone='0987654321',
            gender='Male',
        )
        self.resume = Resume.objects.create(
            user=self.user,
            title='Senior Backend Resume',
            full_name='Alice Smith',
            email='alice@example.com',
            phone='1234567890',
            location='Bengaluru',
            linkedin='https://linkedin.com/in/alice',
            github='https://github.com/alice',
            portfolio='https://alice.dev',
            summary='Building scalable Django systems.',
            template=Resume.TEMPLATE_PROFESSIONAL,
        )
        self.preview_url = reverse('preview_resume', args=[self.resume.id])
        self.client.force_login(self.user)

    def test_final_preview_displays_saved_data_and_hides_editor_controls(self):
        Education.objects.create(
            resume=self.resume,
            institution='IIT Bombay',
            degree='B.Tech',
            start_date=date(2018, 8, 1),
        )
        Experience.objects.create(
            resume=self.resume,
            company='Acme Corp',
            position='Backend Engineer',
            start_date=date(2022, 6, 1),
            currently_working=True,
            description='Led API platform.',
        )
        Project.objects.create(
            resume=self.resume,
            title='Resume Builder',
            description='Full-stack Django app.',
            technologies='Python, Django',
            github_url='https://github.com/alice/rb',
            live_url='https://rb.alice.dev',
        )
        Skill.objects.create(
            resume=self.resume,
            name='Python',
            category='Programming Languages',
        )
        Certification.objects.create(
            resume=self.resume,
            name='AWS Developer',
            organization='AWS',
            issue_date=date(2025, 3, 1),
            credential_url='https://aws.amazon.com/verify/1',
        )

        response = self.client.get(self.preview_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="resume-preview template-professional"')
        self.assertContains(response, 'Alice Smith')
        self.assertContains(response, 'https://linkedin.com/in/alice')
        self.assertContains(response, 'IIT Bombay')
        self.assertContains(response, 'Backend Engineer')
        self.assertContains(response, 'Resume Builder')
        self.assertContains(response, 'Programming Languages:')
        self.assertContains(response, 'AWS Developer')
        self.assertContains(response, 'https://aws.amazon.com/verify/1')

        self.assertNotContains(response, 'Save Personal Information')
        self.assertNotContains(response, 'Save Template')
        self.assertNotContains(response, 'preview-education-live')
        self.assertNotContains(response, 'No education added yet.')

    def test_final_preview_avoids_empty_sections(self):
        self.resume.summary = ''
        self.resume.save()

        response = self.client.get(self.preview_url)
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Professional Summary')
        self.assertNotContains(response, '<h2>Education</h2>')
        self.assertNotContains(response, '<h2>Experience</h2>')
        self.assertNotContains(response, '<h2>Projects</h2>')
        self.assertNotContains(response, '<h2>Technical Skills</h2>')
        self.assertNotContains(response, '<h2>Certifications</h2>')

    def test_final_preview_requires_login_and_ownership(self):
        self.client.logout()
        anon_resp = self.client.get(self.preview_url)
        self.assertEqual(anon_resp.status_code, 302)

        self.client.force_login(self.other_user)
        other_resp = self.client.get(self.preview_url)
        self.assertEqual(other_resp.status_code, 404)

    def test_editor_and_dashboard_link_to_final_preview(self):
        editor_resp = self.client.get(reverse('edit_resume', args=[self.resume.id]))
        self.assertContains(editor_resp, self.preview_url)

        dashboard_resp = self.client.get(reverse('dashboard'))
        self.assertContains(dashboard_resp, self.preview_url)


class PDFGenerationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='alice_pdf',
            password='password123',
            phone='1234567890',
            gender='Female',
        )
        self.other_user = User.objects.create_user(
            username='bob_pdf',
            password='password123',
            phone='0987654321',
            gender='Male',
        )
        self.resume = Resume.objects.create(
            user=self.user,
            title='Alice PDF Resume',
            full_name='Alice & Smith',
            email='alice@example.com',
            phone='1234567890',
            location='Bengaluru',
            linkedin='https://linkedin.com/in/alice',
            github='https://github.com/alice',
            portfolio='https://alice.dev',
            summary='Short summary with C++ & Python <3.',
        )
        self.download_url = reverse('download_resume_pdf', args=[self.resume.id])
        self.client.force_login(self.user)

    def test_download_pdf_across_all_five_templates(self):
        for key, _ in Resume.TEMPLATE_CHOICES:
            self.resume.template = key
            self.resume.save()

            response = self.client.get(self.download_url)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response['Content-Type'], 'application/pdf')
            self.assertIn(
                'attachment; filename="alice-pdf-resume.pdf"',
                response['Content-Disposition'],
            )
            self.assertTrue(response.content.startswith(b'%PDF-'))
            self.assertIn(b'%%EOF', response.content)
            self.assertIn(b'https://linkedin.com/in/alice', response.content)

    def test_long_multipage_resume_pdf_generates_multiple_pages_and_links(self):
        long_paragraph = (
            'Designed and operated distributed backend services using Python, Django, '
            'PostgreSQL, and Redis handling high throughput workloads across regions. '
        ) * 12

        for idx in range(4):
            Education.objects.create(
                resume=self.resume,
                institution=f'University {idx + 1}',
                degree=f'Degree {idx + 1}',
                field_of_study='Computer Science & Engineering',
                start_date=date(2016 + idx, 8, 1),
                end_date=date(2020 + idx, 5, 1),
                description=long_paragraph,
            )
            Experience.objects.create(
                resume=self.resume,
                company=f'Company {idx + 1} & Co',
                position=f'Senior Engineer {idx + 1}',
                start_date=date(2019 + idx, 1, 1),
                currently_working=(idx == 3),
                end_date=None if idx == 3 else date(2020 + idx, 12, 1),
                description=long_paragraph,
            )
            Project.objects.create(
                resume=self.resume,
                title=f'Project {idx + 1}',
                description=long_paragraph,
                technologies='Python, Django, PostgreSQL, Docker, Kubernetes',
                github_url=f'https://github.com/alice/project-{idx + 1}',
                live_url=f'https://project-{idx + 1}.alice.dev',
            )
            Certification.objects.create(
                resume=self.resume,
                name=f'Certification {idx + 1}',
                organization='Cloud Foundation',
                issue_date=date(2025, 1 + idx, 1),
                credential_url=f'https://certs.example.com/{idx + 1}',
            )

        for cat_idx, category in enumerate(['Languages', 'Frameworks', 'Databases', 'Tools']):
            for item_idx in range(10):
                Skill.objects.create(
                    resume=self.resume,
                    name=f'{category}-Skill-{cat_idx}-{item_idx}',
                    category=category,
                )

        response = self.client.get(self.download_url)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.content.startswith(b'%PDF-'))
        # ReportLab writes /Type /Page for each rendered page
        page_count = response.content.count(b'/Type /Page\n') + response.content.count(b'/Type /Page ')
        self.assertGreaterEqual(page_count, 2)
        self.assertIn(b'https://github.com/alice/project-1', response.content)
        self.assertIn(b'https://certs.example.com/1', response.content)

    def test_download_pdf_requires_login_and_ownership(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.download_url).status_code, 302)

        self.client.force_login(self.other_user)
        self.assertEqual(self.client.get(self.download_url).status_code, 404)

    def test_download_buttons_present_in_preview_editor_and_dashboard(self):
        for url in (
            reverse('preview_resume', args=[self.resume.id]),
            reverse('edit_resume', args=[self.resume.id]),
            reverse('dashboard'),
        ):
            resp = self.client.get(url)
            self.assertContains(resp, self.download_url)


class AIAssistantTests(TestCase):
    def setUp(self):
        cache.clear()
        self._env_patcher = patch.dict(
            'os.environ',
            {'GEMINI_API_KEY': '', 'GOOGLE_API_KEY': '', 'OPENAI_API_KEY': ''},
        )
        self._env_patcher.start()
        self.addCleanup(self._env_patcher.stop)
        self.user = User.objects.create_user(
            username='alice_ai',
            password='password123',
            phone='1234567890',
            gender='Female',
        )
        self.other_user = User.objects.create_user(
            username='bob_ai',
            password='password123',
            phone='0987654321',
            gender='Male',
        )
        self.resume = Resume.objects.create(
            user=self.user,
            title='Backend Developer Resume',
            full_name='Alice Smith',
            email='alice@example.com',
            phone='1234567890',
            location='Bengaluru',
            linkedin='https://linkedin.com/in/alice',
        )
        Education.objects.create(
            resume=self.resume,
            institution='IIT Delhi',
            degree='B.Tech',
            field_of_study='Computer Science',
            start_date=date(2019, 8, 1),
        )
        Experience.objects.create(
            resume=self.resume,
            company='Acme Corp',
            position='Backend Developer',
            start_date=date(2023, 6, 1),
            currently_working=True,
            description='Worked on Django REST APIs and responsible for PostgreSQL queries.',
        )
        Project.objects.create(
            resume=self.resume,
            title='Resume Builder',
            description='Built a full-stack web app.',
            technologies='Python, Django',
        )
        Skill.objects.create(
            resume=self.resume,
            name='Python',
            category='Programming Languages',
        )
        Skill.objects.create(
            resume=self.resume,
            name='Django',
            category='Frameworks',
        )
        self.ai_url = reverse('ai_assistant', args=[self.resume.id])
        self.api_summary_url = reverse('generate_ai_summary_api', args=[self.resume.id])
        self.client.force_login(self.user)

    def test_generate_and_apply_summary_fallback_and_api_endpoint(self):
        resp = self.client.post(
            self.ai_url,
            {'action': 'generate_summary', 'target_role': 'Senior Django Developer'},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Senior Django Developer')
        self.assertContains(resp, 'Save Summary to Resume')

        api_resp = self.client.post(
            self.api_summary_url,
            {'target_role': 'Senior Django Developer'},
        )
        self.assertEqual(api_resp.status_code, 200)
        payload = api_resp.json()
        self.assertIn('Senior Django Developer', payload['summary'])
        self.assertTrue(payload['cached'])

        apply_resp = self.client.post(
            self.ai_url,
            {'action': 'apply_summary', 'generated_summary': payload['summary']},
        )
        self.assertEqual(apply_resp.status_code, 200)
        self.resume.refresh_from_db()
        self.assertEqual(self.resume.summary, payload['summary'])

    @patch.dict('os.environ', {'GEMINI_API_KEY': 'secret-test-key'})
    @patch('resumes.ai_services.urllib_request.urlopen')
    def test_ai_provider_used_safely_and_never_leaks_secret(self, mock_urlopen):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            'candidates': [{
                'content': {
                    'parts': [{
                        'text': json.dumps({
                            'summary': 'LLM crafted summary for Django Engineer.'
                        })
                    }]
                }
            }]
        }).encode('utf-8')
        mock_urlopen.return_value.__enter__.return_value = mock_response

        resp = self.client.post(
            self.ai_url,
            {'action': 'generate_summary', 'target_role': 'Django Engineer'},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'LLM crafted summary for Django Engineer.')
        self.assertNotContains(resp, 'secret-test-key')

        # Second identical call hits cache instead of calling external API again
        self.client.post(
            self.ai_url,
            {'action': 'generate_summary', 'target_role': 'Django Engineer'},
        )
        self.assertEqual(mock_urlopen.call_count, 1)

    @patch.dict('os.environ', {'GEMINI_API_KEY': 'secret-test-key'})
    @patch('resumes.ai_services.urllib_request.urlopen', side_effect=TimeoutError('timed out'))
    def test_ai_api_failure_falls_back_gracefully(self, _mock_urlopen):
        resp = self.client.post(
            self.ai_url,
            {'action': 'generate_summary', 'target_role': 'API Developer'},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'API Developer')
        self.assertContains(resp, 'AI service unavailable')
        self.assertNotContains(resp, 'secret-test-key')

    def test_ats_analysis_detects_weak_verbs_missing_keywords_and_disclaimer(self):
        resp = self.client.post(
            self.ai_url,
            {
                'action': 'analyze_ats',
                'job_description': 'Looking for Python, Django, Docker, and PostgreSQL experience.',
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Estimated Score:')
        self.assertContains(resp, 'does not guarantee ATS compatibility or interview selection')
        self.assertContains(resp, 'worked on')
        self.assertContains(resp, 'Docker')

    def test_job_description_matching_and_validation(self):
        invalid_resp = self.client.post(
            self.ai_url,
            {'action': 'match_job', 'job_description': 'too short'},
        )
        self.assertEqual(invalid_resp.status_code, 200)
        self.assertContains(invalid_resp, 'Ensure this value has at least 20 characters')

        valid_resp = self.client.post(
            self.ai_url,
            {
                'action': 'match_job',
                'job_description': (
                    'We need a backend engineer skilled in Python, Django, PostgreSQL, '
                    'Docker, and Kubernetes to build microservices.'
                ),
            },
        )
        self.assertEqual(valid_resp.status_code, 200)
        self.assertContains(valid_resp, 'Matching Skills')
        self.assertContains(valid_resp, 'Missing Skills')
        self.assertContains(valid_resp, 'Python')
        self.assertContains(valid_resp, 'Docker')
        self.assertContains(valid_resp, 'Kubernetes')

    def test_ai_endpoints_require_login_and_ownership(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.ai_url).status_code, 302)
        self.assertEqual(self.client.post(self.api_summary_url).status_code, 302)

        self.client.force_login(self.other_user)
        self.assertEqual(self.client.get(self.ai_url).status_code, 404)
        self.assertEqual(self.client.post(self.api_summary_url).status_code, 404)


class SaaSDashboardMyResumesAndGalleryTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='alice_saas',
            password='password123',
            phone='1234567890',
            gender='Female',
        )
        self.other_user = User.objects.create_user(
            username='bob_saas',
            password='password123',
            phone='0987654321',
            gender='Male',
        )
        self.resume = Resume.objects.create(
            user=self.user,
            title='Backend Resume',
            full_name='Alice Smith',
            email='alice@example.com',
            phone='1234567890',
            summary='Django backend engineer.',
            template=Resume.TEMPLATE_MODERN,
        )
        Education.objects.create(
            resume=self.resume,
            institution='IIT Delhi',
            degree='B.Tech',
            start_date=date(2020, 8, 1),
        )
        Skill.objects.create(
            resume=self.resume,
            name='Python',
            category='Languages',
        )
        self.client.force_login(self.user)

    def test_dashboard_shows_statistics_and_completion(self):
        resp = self.client.get(reverse('dashboard'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Total Resumes')
        self.assertContains(resp, 'Avg. Completion')
        self.assertContains(resp, '57%')

    def test_my_resumes_search_sort_and_duplicate(self):
        Resume.objects.create(
            user=self.user,
            title='Alpha Resume',
            full_name='Alice Smith',
            email='alice@example.com',
            phone='1234567890',
        )

        search_resp = self.client.get(reverse('my_resumes'), {'q': 'Alpha', 'sort': 'title'})
        self.assertEqual(search_resp.status_code, 200)
        self.assertContains(search_resp, 'Alpha Resume')
        self.assertNotContains(search_resp, 'Backend Resume')

        dup_resp = self.client.post(reverse('duplicate_resume', args=[self.resume.id]))
        self.assertRedirects(dup_resp, reverse('my_resumes'))
        self.assertEqual(Resume.objects.filter(user=self.user).count(), 3)
        cloned = Resume.objects.get(title='Backend Resume (Copy)')
        self.assertEqual(cloned.template, Resume.TEMPLATE_MODERN)
        self.assertEqual(cloned.educations.count(), 1)
        self.assertEqual(cloned.skills.count(), 1)

        # Other user cannot duplicate
        self.client.force_login(self.other_user)
        self.assertEqual(
            self.client.post(reverse('duplicate_resume', args=[self.resume.id])).status_code,
            404,
        )

    def test_template_gallery_filter_and_apply_template(self):
        gallery_url = reverse('template_gallery')
        resp = self.client.get(gallery_url, {'category': 'Minimal'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Minimal')
        self.assertNotContains(resp, 'Technical / Developer')

        apply_resp = self.client.post(
            gallery_url,
            {
                'resume_id': self.resume.id,
                'template': Resume.TEMPLATE_TECHNICAL,
            },
        )
        self.assertRedirects(apply_resp, reverse('edit_resume', args=[self.resume.id]))
        self.resume.refresh_from_db()
        self.assertEqual(self.resume.template, Resume.TEMPLATE_TECHNICAL)

    def test_create_resume_respects_template_query_param(self):
        resp = self.client.post(
            reverse('create_resume') + '?template=professional',
            {
                'title': 'Executive Resume',
                'full_name': 'Alice Smith',
                'email': 'alice@example.com',
                'phone': '1234567890',
                'template': 'professional',
            },
        )
        created = Resume.objects.get(title='Executive Resume')
        self.assertRedirects(resp, reverse('edit_resume', args=[created.id]))
        self.assertEqual(created.template, Resume.TEMPLATE_PROFESSIONAL)


class SecurityAndIsolationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='sec_alice',
            password='Password@123',
            phone='1234567890',
            gender='Female',
        )
        self.other = User.objects.create_user(
            username='sec_bob',
            password='Password@123',
            phone='0987654321',
            gender='Male',
        )
        self.resume_a = Resume.objects.create(
            user=self.user,
            title='XSS Test <script>alert(1)</script>',
            full_name='Alice <script>alert(2)</script>',
            email='alice@example.com',
            phone='1234567890',
            summary='<b>Bold</b> & safe',
        )
        self.resume_b = Resume.objects.create(
            user=self.user,
            title='Second Resume',
            full_name='Alice Smith',
            email='alice@example.com',
            phone='1234567890',
        )

    def test_multiple_resumes_and_delete_resume(self):
        self.client.force_login(self.user)
        self.assertEqual(Resume.objects.filter(user=self.user).count(), 2)

        del_url = reverse('delete_resume', args=[self.resume_b.id])
        self.assertEqual(self.client.get(del_url).status_code, 200)
        self.assertRedirects(self.client.post(del_url), reverse('dashboard'))
        self.assertFalse(Resume.objects.filter(id=self.resume_b.id).exists())

    def test_html_content_is_escaped_in_preview_and_editor(self):
        self.client.force_login(self.user)
        preview = self.client.get(reverse('preview_resume', args=[self.resume_a.id]))
        self.assertEqual(preview.status_code, 200)
        self.assertNotContains(preview, '<script>alert(2)</script>')
        self.assertContains(preview, '&lt;script&gt;alert(2)&lt;/script&gt;')

    def test_csrf_enforced_on_resume_mutations(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)
        resp = csrf_client.post(
            reverse('delete_resume', args=[self.resume_a.id]),
        )
        self.assertEqual(resp.status_code, 403)
        self.assertTrue(Resume.objects.filter(id=self.resume_a.id).exists())

    def test_cross_user_isolation_across_all_resume_endpoints(self):
        self.client.force_login(self.other)
        dash = self.client.get(reverse('dashboard'))
        self.assertNotContains(dash, 'Second Resume')

        for url_name in (
            'edit_resume',
            'preview_resume',
            'download_resume_pdf',
            'ai_assistant',
            'delete_resume',
            'add_education',
            'add_experience',
            'add_project',
            'add_skill',
            'add_certification',
        ):
            self.assertEqual(
                self.client.get(reverse(url_name, args=[self.resume_a.id])).status_code,
                404,
            )

        self.assertEqual(
            self.client.post(
                reverse('template_gallery'),
                {'resume_id': self.resume_a.id, 'template': Resume.TEMPLATE_MODERN},
            ).status_code,
            404,
        )
