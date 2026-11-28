from django.conf import settings
from django.db import models


class Resume(models.Model):

    TEMPLATE_CLASSIC = 'classic'
    TEMPLATE_MODERN = 'modern'
    TEMPLATE_MINIMAL = 'minimal'
    TEMPLATE_PROFESSIONAL = 'professional'
    TEMPLATE_TECHNICAL = 'technical'

    TEMPLATE_CHOICES = [
        (TEMPLATE_CLASSIC, 'Classic'),
        (TEMPLATE_MODERN, 'Modern'),
        (TEMPLATE_MINIMAL, 'Minimal'),
        (TEMPLATE_PROFESSIONAL, 'Professional'),
        (TEMPLATE_TECHNICAL, 'Technical / Developer'),
    ]

    TEMPLATE_OPTIONS = [
        {
            'key': TEMPLATE_CLASSIC,
            'name': 'Classic',
            'category': 'Professional',
            'description': 'Traditional centered serif layout with crisp dividers.',
        },
        {
            'key': TEMPLATE_MODERN,
            'name': 'Modern',
            'category': 'Modern',
            'description': 'Clean sans-serif design with bold accent bar.',
        },
        {
            'key': TEMPLATE_MINIMAL,
            'name': 'Minimal',
            'category': 'Minimal',
            'description': 'Airy typography with understated section dividers.',
        },
        {
            'key': TEMPLATE_PROFESSIONAL,
            'name': 'Professional',
            'category': 'Professional',
            'description': 'Executive dark header band with structured hierarchy.',
        },
        {
            'key': TEMPLATE_TECHNICAL,
            'name': 'Technical / Developer',
            'category': 'Creative',
            'description': 'Developer-focused styling with monospace headings.',
        },
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='resumes'
    )

    title = models.CharField(max_length=100)

    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)

    location = models.CharField(
        max_length=150,
        blank=True
    )

    linkedin = models.URLField(blank=True)
    github = models.URLField(blank=True)
    portfolio = models.URLField(blank=True)

    summary = models.TextField(blank=True)

    template = models.CharField(
        max_length=50,
        choices=TEMPLATE_CHOICES,
        default=TEMPLATE_CLASSIC
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.title


class Education(models.Model):

    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name='educations'
    )

    institution = models.CharField(max_length=200)
    degree = models.CharField(max_length=150)

    field_of_study = models.CharField(
        max_length=150,
        blank=True
    )

    start_date = models.DateField()

    end_date = models.DateField(
        null=True,
        blank=True
    )

    description = models.TextField(
        blank=True
    )

    def __str__(self):
        return f"{self.degree} - {self.institution}"


class Experience(models.Model):

    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name='experiences'
    )

    company = models.CharField(max_length=200)
    position = models.CharField(max_length=150)

    start_date = models.DateField()

    end_date = models.DateField(
        null=True,
        blank=True
    )

    currently_working = models.BooleanField(
        default=False
    )

    description = models.TextField()

    def __str__(self):
        return f"{self.position} - {self.company}"


class Project(models.Model):

    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name='projects'
    )

    title = models.CharField(max_length=200)

    description = models.TextField()

    technologies = models.CharField(
        max_length=300,
        blank=True
    )

    github_url = models.URLField(blank=True)
    live_url = models.URLField(blank=True)

    def __str__(self):
        return self.title


class Skill(models.Model):

    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name='skills'
    )

    name = models.CharField(max_length=100)

    category = models.CharField(
        max_length=100,
        blank=True
    )

    def __str__(self):
        return self.name


class Certification(models.Model):

    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name='certifications'
    )

    name = models.CharField(max_length=200)

    organization = models.CharField(
        max_length=200
    )

    issue_date = models.DateField(
        null=True,
        blank=True
    )

    credential_url = models.URLField(
        blank=True
    )

    def __str__(self):
        return self.name