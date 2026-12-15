from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from .models import HandoverEntry


User = get_user_model()


class HandoverManagementTests(TestCase):

    def setUp(self):

        self.member1 = User.objects.create_user(
            username='member1',
            email='member1@example.com',
            password='TestPassword123!',
            role=User.Role.MEMBER
        )

        self.member2 = User.objects.create_user(
            username='member2',
            email='member2@example.com',
            password='TestPassword123!',
            role=User.Role.MEMBER
        )

        self.member3 = User.objects.create_user(
            username='member3',
            email='member3@example.com',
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

    def create_entry(
        self,
        creator,
        assignee=None,
        title='Website Development',
        task_description='Continue the assigned project task.',
        progress=HandoverEntry.Progress.NOT_STARTED
    ):
        return HandoverEntry.objects.create(
            title=title,
            task_description=task_description,
            progress=progress,
            instructions='Follow the project documentation.',
            pending_work='Complete the remaining pages.',
            created_by=creator,
            assigned_to=assignee
        )   

    def login_user(self, user):

        self.client.force_login(user)

    def test_login_required_for_handover_list(self):

        response = self.client.get(
            reverse('handovers:list')
        )

        self.assertEqual(response.status_code, 302)

    def test_member_can_create_handover(self):

        self.login_user(self.member1)

        response = self.client.post(
            reverse('handovers:create'),
            {
                'title': 'Website Development',
                'task_description': 'Continue website development.',
                'progress': 'NOT_STARTED',
                'instructions': 'Follow the project documentation.',
                'pending_work': 'Complete remaining pages.',
                'assigned_to': self.member2.pk,
            }
        )

        self.assertEqual(response.status_code, 302)

        entry = HandoverEntry.objects.get(
            title='Website Development'
        )

        self.assertEqual(entry.created_by, self.member1)
        self.assertEqual(entry.assigned_to, self.member2)

    def test_member_cannot_assign_handover_to_self(self):

        self.login_user(self.member1)

        response = self.client.post(
            reverse('handovers:create'),
            {
                'title': 'Website Development',
                'task_description': 'Continue website development.',
                'progress': 'NOT_STARTED',
                'instructions': 'Follow the project documentation.',
                'pending_work': '',
                'assigned_to': self.member1.pk,
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(HandoverEntry.objects.count(), 0)

    def test_empty_title_is_rejected(self):

        self.login_user(self.member1)

        response = self.client.post(
            reverse('handovers:create'),
            {
                'title': '',
                'task_description': 'Continue website development.',
                'progress': 'NOT_STARTED',
                'instructions': 'Follow the project documentation.',
                'pending_work': '',
                'assigned_to': self.member2.pk,
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(HandoverEntry.objects.count(), 0)

    def test_member_only_sees_relevant_records(self):

        self.create_entry(self.member1, self.member2)
        self.create_entry(self.manager, self.member2)
        self.create_entry(self.manager)

        self.login_user(self.member2)

        response = self.client.get(
            reverse('handovers:list')
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['entries']), 2)

    def test_manager_can_view_all_records(self):

        self.create_entry(self.member1)
        self.create_entry(self.member2)

        self.login_user(self.manager)

        response = self.client.get(
            reverse('handovers:list')
        )

        self.assertEqual(len(response.context['entries']), 2)

    def test_admin_can_view_all_records(self):

        self.create_entry(self.member1)
        self.create_entry(self.member2)

        self.login_user(self.admin)

        response = self.client.get(
            reverse('handovers:list')
        )

        self.assertEqual(len(response.context['entries']), 2)

    def test_creator_can_view_own_record(self):

        entry = self.create_entry(self.member1)

        self.login_user(self.member1)

        response = self.client.get(
            reverse(
                'handovers:detail',
                kwargs={'pk': entry.pk}
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_unrelated_member_cannot_view_record(self):

        entry = self.create_entry(
            self.member1,
            self.member2
        )

        self.login_user(self.member3)

        response = self.client.get(
            reverse(
                'handovers:detail',
                kwargs={'pk': entry.pk}
            )
        )

        self.assertEqual(response.status_code, 403)

    def test_creator_can_update_own_record(self):

        entry = self.create_entry(self.member1)

        self.login_user(self.member1)

        response = self.client.post(
            reverse(
                'handovers:update',
                kwargs={'pk': entry.pk}
            ),
            {
                'title': 'Updated Website Development',
                'task_description': 'Continue the updated website.',
                'progress': 'IN_PROGRESS',
                'instructions': 'Follow the updated documentation.',
                'pending_work': 'Finish remaining pages.',
                'assigned_to': self.member2.pk,
            }
        )

        self.assertEqual(response.status_code, 302)

        entry.refresh_from_db()

        self.assertEqual(
            entry.title,
            'Updated Website Development'
        )

    def test_assigned_member_cannot_edit_another_members_record(self):

        entry = self.create_entry(
            self.member1,
            self.member2
        )

        self.login_user(self.member2)

        response = self.client.get(
            reverse(
                'handovers:update',
                kwargs={'pk': entry.pk}
            )
        )

        self.assertEqual(response.status_code, 403)

    def test_creator_can_delete_own_record(self):

        entry = self.create_entry(self.member1)

        self.login_user(self.member1)

        response = self.client.post(
            reverse(
                'handovers:delete',
                kwargs={'pk': entry.pk}
            )
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            HandoverEntry.objects.filter(pk=entry.pk).exists()
        )

    def test_assigned_member_cannot_delete_another_members_record(self):

        entry = self.create_entry(
            self.member1,
            self.member2
        )

        self.login_user(self.member2)

        response = self.client.post(
            reverse(
                'handovers:delete',
                kwargs={'pk': entry.pk}
            )
        )

        self.assertEqual(response.status_code, 403)
        self.assertTrue(
            HandoverEntry.objects.filter(pk=entry.pk).exists()
        )

    def test_assigned_member_can_update_progress(self):

        entry = self.create_entry(
            self.member1,
            self.member2
        )

        self.login_user(self.member2)

        response = self.client.post(
            reverse(
                'handovers:progress_update',
                kwargs={'pk': entry.pk}
            ),
            {
                'progress': 'COMPLETED',
                'pending_work': 'No remaining work.'
            }
        )

        self.assertEqual(response.status_code, 302)

        entry.refresh_from_db()

        self.assertEqual(
            entry.progress,
            HandoverEntry.Progress.COMPLETED
        )

    def test_unassigned_member_cannot_update_progress(self):

        entry = self.create_entry(
            self.member1,
            self.member2
        )

        self.login_user(self.member3)

        response = self.client.post(
            reverse(
                'handovers:progress_update',
                kwargs={'pk': entry.pk}
            ),
            {
                'progress': 'COMPLETED',
                'pending_work': ''
            }
        )

        self.assertEqual(response.status_code, 403)

    def test_manager_can_edit_any_record(self):

        entry = self.create_entry(self.member1)

        self.login_user(self.manager)

        response = self.client.get(
            reverse(
                'handovers:update',
                kwargs={'pk': entry.pk}
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_search_by_title(self):

        self.create_entry(
            self.member1,
            title='Website Development'
        )

        self.create_entry(
            self.member2,
            title='Database Maintenance'
        )

        self.login_user(self.manager)

        response = self.client.get(
            reverse('handovers:list'),
            {'q': 'Website'}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['entries']), 1)
        self.assertEqual(
            response.context['entries'][0].title,
            'Website Development'
        )

    def test_search_by_task_description(self):

        self.create_entry(
            self.member1,
            task_description='Prepare project documentation.'
        )

        self.create_entry(
            self.member2,
            task_description='Review system requirements.'
        )

        self.login_user(self.manager)

        response = self.client.get(
            reverse('handovers:list'),
            {'q': 'documentation'}
        )

        self.assertEqual(len(response.context['entries']), 1)

    def test_search_by_creator_username(self):

        self.create_entry(self.member1)
        self.create_entry(self.member2)

        self.login_user(self.manager)

        response = self.client.get(
            reverse('handovers:list'),
            {'q': 'member1'}
        )

        self.assertEqual(len(response.context['entries']), 1)
        self.assertEqual(
            response.context['entries'][0].created_by,
            self.member1
        )

    def test_search_by_assigned_member_username(self):

        self.create_entry(self.member1, self.member2)
        self.create_entry(self.member1, self.member3)

        self.login_user(self.manager)

        response = self.client.get(
            reverse('handovers:list'),
            {'q': 'member2'}
        )

        self.assertEqual(len(response.context['entries']), 1)
        self.assertEqual(
            response.context['entries'][0].assigned_to,
            self.member2
        )

    def test_search_in_assigned_handovers(self):

        self.create_entry(
            self.member1,
            self.member2,
            title='Website Development'
        )

        self.create_entry(
            self.member1,
            self.member2,
            title='Database Maintenance'
        )

        self.login_user(self.member2)

        response = self.client.get(
            reverse('handovers:assigned'),
            {'q': 'Website'}
        )

        self.assertEqual(len(response.context['entries']), 1)

    def test_search_in_completed_history(self):

        self.create_entry(
            self.member1,
            self.member2,
            title='Completed Website',
            progress=HandoverEntry.Progress.COMPLETED
        )

        self.create_entry(
            self.member1,
            self.member2,
            title='Active Website',
            progress=HandoverEntry.Progress.IN_PROGRESS
        )

        self.login_user(self.manager)

        response = self.client.get(
            reverse('handovers:history'),
            {'q': 'Website'}
        )

        self.assertEqual(len(response.context['entries']), 1)
        self.assertEqual(
            response.context['entries'][0].progress,
            HandoverEntry.Progress.COMPLETED
        )

    def test_search_with_no_matching_records(self):

        self.create_entry(self.member1)

        self.login_user(self.manager)

        response = self.client.get(
            reverse('handovers:list'),
            {'q': 'NoSuchHandover'}
        )

        self.assertEqual(len(response.context['entries']), 0)