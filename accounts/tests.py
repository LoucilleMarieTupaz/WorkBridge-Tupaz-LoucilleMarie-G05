from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse


User = get_user_model()


class AccountFeatureTests(TestCase):

    def setUp(self):

        self.member = User.objects.create_user(
            username='member1',
            email='member1@example.com',
            password='TestPassword123!',
            role=User.Role.MEMBER
        )

        self.manager = User.objects.create_user(
            username='manager1',
            email='manager1@example.com',
            password='TestPassword123!',
            role=User.Role.PROJECT_MANAGER
        )

        self.admin = User.objects.create_user(
            username='admin1',
            email='admin1@example.com',
            password='TestPassword123!',
            role=User.Role.ADMIN
        )

    def test_registration_creates_member_account(self):

        response = self.client.post(
            reverse('accounts:register'),
            {
                'username': 'newmember',
                'first_name': 'New',
                'last_name': 'Member',
                'email': 'newmember@example.com',
                'password1': 'SafePassword123!',
                'password2': 'SafePassword123!',
            }
        )

        self.assertEqual(response.status_code, 302)

        user = User.objects.get(username='newmember')

        self.assertEqual(user.role, User.Role.MEMBER)
        self.assertTrue(user.check_password('SafePassword123!'))

    def test_registration_rejects_duplicate_email(self):

        response = self.client.post(
            reverse('accounts:register'),
            {
                'username': 'anothermember',
                'first_name': 'Another',
                'last_name': 'Member',
                'email': self.member.email,
                'password1': 'SafePassword123!',
                'password2': 'SafePassword123!',
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username='anothermember').exists()
        )

    def test_user_can_login(self):

        response = self.client.post(
            reverse('accounts:login'),
            {
                'username': 'member1',
                'password': 'TestPassword123!',
            }
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            response.wsgi_request.user.is_authenticated
        )

    def test_invalid_login_is_rejected(self):

        response = self.client.post(
            reverse('accounts:login'),
            {
                'username': 'member1',
                'password': 'WrongPassword123!',
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            response.wsgi_request.user.is_authenticated
        )

    def test_user_can_logout(self):

        self.client.force_login(self.member)

        response = self.client.post(
            reverse('accounts:logout')
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            response.wsgi_request.user.is_authenticated
        )

    def test_member_dashboard_redirect(self):

        self.client.force_login(self.member)

        response = self.client.get(
            reverse('accounts:dashboard')
        )

        self.assertRedirects(
            response,
            reverse('accounts:member_dashboard'),
            fetch_redirect_response=False
        )

    def test_manager_dashboard_redirect(self):

        self.client.force_login(self.manager)

        response = self.client.get(
            reverse('accounts:dashboard')
        )

        self.assertRedirects(
            response,
            reverse('accounts:manager_dashboard'),
            fetch_redirect_response=False
        )

    def test_admin_dashboard_redirect(self):

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse('accounts:dashboard')
        )

        self.assertRedirects(
            response,
            reverse('accounts:admin_dashboard'),
            fetch_redirect_response=False
        )

    def test_member_cannot_access_admin_dashboard(self):

        self.client.force_login(self.member)

        response = self.client.get(
            reverse('accounts:admin_dashboard')
        )

        self.assertEqual(response.status_code, 403)

    def test_member_cannot_access_manager_dashboard(self):

        self.client.force_login(self.member)

        response = self.client.get(
            reverse('accounts:manager_dashboard')
        )

        self.assertEqual(response.status_code, 403)

    def test_user_can_update_profile(self):

        self.client.force_login(self.member)

        response = self.client.post(
            reverse('accounts:profile'),
            {
                'username': 'member1',
                'first_name': 'Updated',
                'last_name': 'Member',
                'email': 'updated@example.com',
            }
        )

        self.assertEqual(response.status_code, 302)

        self.member.refresh_from_db()

        self.assertEqual(self.member.first_name, 'Updated')
        self.assertEqual(self.member.email, 'updated@example.com')

    def test_user_cannot_use_another_users_email(self):

        self.client.force_login(self.member)

        response = self.client.post(
            reverse('accounts:profile'),
            {
                'username': 'member1',
                'first_name': 'Updated',
                'last_name': 'Member',
                'email': self.manager.email,
            }
        )

        self.assertEqual(response.status_code, 200)

        self.member.refresh_from_db()

        self.assertNotEqual(self.member.email, self.manager.email)

    def test_admin_can_view_user_list(self):
        self.client.force_login(self.admin)

        response = self.client.get(reverse('accounts:user_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.member.username)

    def test_non_admin_cannot_access_user_management(self):
        self.client.force_login(self.member)

        list_response = self.client.get(reverse('accounts:user_list'))
        edit_response = self.client.get(
            reverse('accounts:user_edit', kwargs={'pk': self.member.pk})
        )

        self.assertEqual(list_response.status_code, 403)
        self.assertEqual(edit_response.status_code, 403)

    def test_admin_can_update_user_role_and_status(self):
        self.client.force_login(self.admin)

        response = self.client.post(
            reverse('accounts:user_edit', kwargs={'pk': self.member.pk}),
            {
                'first_name': 'Updated',
                'last_name': 'Member',
                'email': self.member.email,
                'role': User.Role.PROJECT_MANAGER,
                'is_active': False,
            }
        )

        self.assertEqual(response.status_code, 302)
        self.member.refresh_from_db()
        self.assertEqual(self.member.role, User.Role.PROJECT_MANAGER)
        self.assertFalse(self.member.is_active)

    def test_admin_cannot_deactivate_own_account(self):
        self.client.force_login(self.admin)

        response = self.client.post(
            reverse('accounts:user_edit', kwargs={'pk': self.admin.pk}),
            {
                'first_name': 'Admin',
                'last_name': 'User',
                'email': self.admin.email,
                'role': User.Role.MEMBER,
                'is_active': False,
            }
        )

        self.assertEqual(response.status_code, 200)
        self.admin.refresh_from_db()
        self.assertEqual(self.admin.role, User.Role.ADMIN)
        self.assertTrue(self.admin.is_active)

    def test_unknown_user_edit_returns_404(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse('accounts:user_edit', kwargs={'pk': 99999})
        )

        self.assertEqual(response.status_code, 404)