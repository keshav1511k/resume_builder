from django import forms

from .models import *


class ResumeForm(forms.ModelForm):

    class Meta:
        model = Resume

        fields = [
            'title',
            'full_name',
            'email',
            'phone',
            'location',
            'linkedin',
            'github',
            'portfolio',
            'summary',
        ]

        widgets = {
            'summary': forms.Textarea(
                attrs={
                    'rows': 5
                }
            ),
        }


class ResumeTemplateForm(forms.ModelForm):

    class Meta:
        model = Resume
        fields = ['template']


class AISummaryForm(forms.Form):
    target_role = forms.CharField(
        max_length=120,
        required=False,
        strip=True,
    )


class ATSAnalysisForm(forms.Form):
    job_description = forms.CharField(
        max_length=15000,
        required=False,
        strip=True,
        widget=forms.Textarea(attrs={'rows': 5}),
    )


class JobMatchForm(forms.Form):
    job_description = forms.CharField(
        min_length=20,
        max_length=15000,
        required=True,
        strip=True,
        widget=forms.Textarea(attrs={'rows': 6}),
    )

class EducationForm(forms.ModelForm):

    class Meta:
        model = Education

        fields = [
            'institution',
            'degree',
            'field_of_study',
            'start_date',
            'end_date',
            'description',
        ]

        widgets = {
            'start_date': forms.DateInput(
                attrs={'type': 'date'}
            ),

            'end_date': forms.DateInput(
                attrs={'type': 'date'}
            ),

            'description': forms.Textarea(
                attrs={'rows': 4}
            ),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')

        if start_date and end_date and end_date < start_date:
            self.add_error(
                'end_date',
                'End date cannot be earlier than start date.'
            )

        return cleaned_data


class ExperienceForm(forms.ModelForm):

    class Meta:
        model = Experience

        fields = [
            'company',
            'position',
            'start_date',
            'end_date',
            'currently_working',
            'description',
        ]

        widgets = {
            'start_date': forms.DateInput(
                attrs={'type': 'date'}
            ),

            'end_date': forms.DateInput(
                attrs={'type': 'date'}
            ),

            'description': forms.Textarea(
                attrs={'rows': 5}
            ),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        currently_working = cleaned_data.get('currently_working')

        if currently_working:
            cleaned_data['end_date'] = None
        elif start_date and end_date and end_date < start_date:
            self.add_error(
                'end_date',
                'End date cannot be earlier than start date.'
            )

        return cleaned_data

class ProjectForm(forms.ModelForm):

    class Meta:
        model = Project

        fields = [
            'title',
            'description',
            'technologies',
            'github_url',
            'live_url',
        ]

        widgets = {
            'description': forms.Textarea(
                attrs={'rows': 5}
            ),
        }

class SkillForm(forms.ModelForm):

    class Meta:
        model = Skill

        fields = [
            'name',
            'category',
        ]

class CertificationForm(forms.ModelForm):

    class Meta:
        model = Certification

        fields = [
            'name',
            'organization',
            'issue_date',
            'credential_url',
        ]

        widgets = {
            'issue_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }

