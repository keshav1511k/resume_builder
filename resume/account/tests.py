from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from resumes.models import (
    Certification,
    Education,
    Experience,
    Project,
    Resume,
    Skill,
)


User = get_user_model()


class RouteAndAuthFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='login_user',
            email='login_user@example.com',
            password='Password@123',
            phone='1234567890',
            gender='Other',
        )

    def test_valid_login_with_email_redirects_to_dashboard(self):
        response = self.client.post(
            reverse('userlogin'),
            {'username': 'login_user@example.com', 'password': 'Password@123'},
        )
        self.assertRedirects(response, reverse('dashboard'))

    def test_delete_account_removes_user_and_redirects_to_login(self):
        self.client.force_login(self.user)
        confirm_page = self.client.get(reverse('delete_account'))
        self.assertEqual(confirm_page.status_code, 200)

        post_resp = self.client.post(reverse('delete_account'))
        self.assertRedirects(post_resp, reverse('userlogin'))
        self.assertFalse(User.objects.filter(id=self.user.id).exists())

    def test_root_route_is_login_page(self):
        self.assertEqual(reverse('userlogin'), '/')
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Welcome Back')
        self.assertContains(response, 'Sign In')

    def test_legacy_account_prefix_redirects_to_root_login(self):
        for legacy_path in ('/account', '/account/'):
            response = self.client.get(legacy_path)
            self.assertRedirects(response, '/')

    def test_valid_login_redirects_to_dashboard(self):
        response = self.client.post(
            reverse('userlogin'),
            {'username': 'login_user', 'password': 'Password@123'},
        )
        self.assertRedirects(response, reverse('dashboard'))

    def test_valid_login_respects_safe_next_url(self):
        target = reverse('create_resume')
        response = self.client.post(
            reverse('userlogin'),
            {'username': 'login_user', 'password': 'Password@123', 'next': target},
        )
        self.assertRedirects(response, target)

    def test_invalid_login_redirects_back_to_login(self):
        response = self.client.post(
            reverse('userlogin'),
            {'username': 'login_user', 'password': 'wrong'},
        )
        self.assertRedirects(response, reverse('userlogin'))

    def test_public_and_protected_account_routes(self):
        self.assertEqual(self.client.get(reverse('register')).status_code, 200)
        self.assertEqual(self.client.get(reverse('forget_password')).status_code, 200)

        for protected_name in ('profile', 'update_profile', 'reset_password'):
            resp = self.client.get(reverse(protected_name))
            self.assertEqual(resp.status_code, 302)

        self.client.force_login(self.user)
        for protected_name in ('profile', 'update_profile', 'reset_password'):
            resp = self.client.get(reverse(protected_name))
            self.assertEqual(resp.status_code, 200)

        # Updating profile with empty date_of_birth should not error
        upd_resp = self.client.post(
            reverse('update_profile'),
            {
                'username': 'login_user',
                'first_name': 'Alice',
                'last_name': 'Smith',
                'email': 'alice@example.com',
                'phone': '9998887776',
                'gender': 'Female',
                'date_of_birth': '',
            },
        )
        self.assertRedirects(upd_resp, reverse('profile'))

        logout_resp = self.client.get(reverse('userlogout'))
        self.assertRedirects(logout_resp, reverse('userlogin'))

    def test_all_resume_routes_resolve_and_render(self):
        self.client.force_login(self.user)
        resume = Resume.objects.create(
            user=self.user,
            title='Route Check Resume',
            full_name='Alice Smith',
            email='alice@example.com',
            phone='1234567890',
        )
        edu = Education.objects.create(
            resume=resume,
            institution='Uni',
            degree='B.Tech',
            start_date='2020-08-01',
        )
        exp = Experience.objects.create(
            resume=resume,
            company='Acme',
            position='Dev',
            start_date='2023-01-01',
            description='Built APIs',
        )
        proj = Project.objects.create(
            resume=resume,
            title='Proj',
            description='App',
        )
        skill = Skill.objects.create(
            resume=resume,
            name='Python',
            category='Languages',
        )
        cert = Certification.objects.create(
            resume=resume,
            name='Cert',
            organization='Org',
        )

        get_urls = [
            reverse('dashboard'),
            reverse('create_resume'),
            reverse('edit_resume', args=[resume.id]),
            reverse('preview_resume', args=[resume.id]),
            reverse('download_resume_pdf', args=[resume.id]),
            reverse('ai_assistant', args=[resume.id]),
            reverse('delete_resume', args=[resume.id]),
            reverse('add_education', args=[resume.id]),
            reverse('edit_education', args=[resume.id, edu.id]),
            reverse('delete_education', args=[resume.id, edu.id]),
            reverse('add_experience', args=[resume.id]),
            reverse('edit_experience', args=[resume.id, exp.id]),
            reverse('delete_experience', args=[resume.id, exp.id]),
            reverse('add_project', args=[resume.id]),
            reverse('edit_project', args=[resume.id, proj.id]),
            reverse('delete_project', args=[resume.id, proj.id]),
            reverse('add_skill', args=[resume.id]),
            reverse('edit_skill', args=[resume.id, skill.id]),
            reverse('delete_skill', args=[resume.id, skill.id]),
            reverse('add_certification', args=[resume.id]),
            reverse('edit_certification', args=[resume.id, cert.id]),
            reverse('delete_certification', args=[resume.id, cert.id]),
        ]

        for url in get_urls:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f'Failed on route {url}')

    def test_registration_password_validation_and_success(self):
        # Mismatched confirm_password rejected
        mismatch = self.client.post(
            reverse('register'),
            {
                'first_name': 'Jane',
                'last_name': 'Doe',
                'username': 'jane_doe',
                'email': 'jane@example.com',
                'password': 'Password@123',
                'confirm_password': 'Other@123',
                'phone': '1234567890',
                'gender': 'Female',
            },
        )
        self.assertRedirects(mismatch, reverse('register'))
        self.assertFalse(User.objects.filter(username='jane_doe').exists())

        # Weak password rejected
        weak = self.client.post(
            reverse('register'),
            {
                'first_name': 'Jane',
                'last_name': 'Doe',
                'username': 'jane_doe',
                'email': 'jane@example.com',
                'password': 'weak',
                'confirm_password': 'weak',
                'phone': '1234567890',
                'gender': 'Female',
            },
        )
        self.assertRedirects(weak, reverse('register'))
        self.assertFalse(User.objects.filter(username='jane_doe').exists())

        # Valid registration creates user and redirects to login
        ok = self.client.post(
            reverse('register'),
            {
                'first_name': 'Jane',
                'last_name': 'Doe',
                'username': 'jane_doe',
                'email': 'jane@example.com',
                'password': 'Password@123',
                'confirm_password': 'Password@123',
                'phone': '1234567890',
                'gender': 'Female',
                'date_of_birth': '',
            },
        )
        self.assertRedirects(ok, reverse('userlogin'))
        self.assertTrue(User.objects.filter(username='jane_doe').exists())

    def test_reset_password_requires_old_password_verification_and_username_uniqueness(self):
        User.objects.create_user(
            username='taken_name',
            password='Password@123',
            phone='1111111111',
            gender='Male',
        )
        self.client.force_login(self.user)

        # Direct attempt to post new_password without verifying old_password must fail
        bypass = self.client.post(
            reverse('reset_password'),
            {'new_password': 'NewPassword@123', 'confirm_password': 'NewPassword@123'},
        )
        self.assertRedirects(bypass, reverse('reset_password'))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('Password@123'))

        # Updating profile to an existing username should not crash with IntegrityError
        dup_username = self.client.post(
            reverse('update_profile'),
            {'username': 'taken_name', 'email': 'login_user@example.com'},
        )
        self.assertRedirects(dup_username, reverse('update_profile'))
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, 'login_user')
