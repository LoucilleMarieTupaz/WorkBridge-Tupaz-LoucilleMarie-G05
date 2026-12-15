from django import forms
from django.contrib.auth import get_user_model
from .models import HandoverEntry


User = get_user_model()


class HandoverEntryForm(forms.ModelForm):

    class Meta:
        model = HandoverEntry

        fields = [
            'title',
            'task_description',
            'progress',
            'instructions',
            'pending_work',
            'assigned_to',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Enter handover title'
            }),

            'task_description': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Describe the task'
            }),

            'instructions': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Enter instructions for the next member'
            }),

            'pending_work': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Enter remaining work, if any'
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        self.requesting_user = user

        super().__init__(*args, **kwargs)

        self.fields['assigned_to'].queryset = User.objects.filter(
            role=User.Role.MEMBER,
            is_active=True
        ).order_by('username')

        self.fields['assigned_to'].required = False

        self.fields['assigned_to'].empty_label = 'Select a project member'

    def clean_title(self):
        title = self.cleaned_data.get('title', '').strip()

        if not title:
            raise forms.ValidationError(
                'The handover title is required.'
            )

        if len(title) < 3:
            raise forms.ValidationError(
                'The handover title must be at least 3 characters long.'
            )

        return title

    def clean_task_description(self):
        description = self.cleaned_data.get('task_description', '').strip()

        if not description:
            raise forms.ValidationError(
                'The task description cannot be blank.'
            )

        return description

    def clean_instructions(self):
        instructions = self.cleaned_data.get('instructions', '').strip()

        if not instructions:
            raise forms.ValidationError(
                'Instructions cannot be blank.'
            )

        return instructions

    def clean_pending_work(self):
        return self.cleaned_data.get('pending_work', '').strip()

    def clean(self):
        cleaned_data = super().clean()

        assigned_to = cleaned_data.get('assigned_to')
        progress = cleaned_data.get('progress')
        pending_work = cleaned_data.get('pending_work', '')

        if (
            assigned_to
            and self.requesting_user
            and assigned_to.pk == self.requesting_user.pk
        ):
            self.add_error(
                'assigned_to',
                'You cannot assign the handover to yourself.'
            )

        if (
            progress
            and progress != HandoverEntry.Progress.COMPLETED
            and not pending_work
        ):
            self.add_error(
                'pending_work',
                'Pending work is required unless the handover is marked as Completed.'
            )

        return cleaned_data

class HandoverProgressForm(forms.ModelForm):

    class Meta:
        model = HandoverEntry

        fields = [
            'progress',
            'pending_work',
        ]

        widgets = {
            'pending_work': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Describe the remaining work'
            }),
        }

    def clean_pending_work(self):
        return self.cleaned_data.get('pending_work', '').strip()

    def clean(self):
        cleaned_data = super().clean()

        progress = cleaned_data.get('progress')
        pending_work = cleaned_data.get('pending_work', '')

        if (
            progress
            and progress != HandoverEntry.Progress.COMPLETED
            and not pending_work
        ):
            self.add_error(
                'pending_work',
                'Please describe the remaining pending work before saving.'
            )

        return cleaned_data