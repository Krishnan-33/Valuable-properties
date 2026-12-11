"""Models for Valuable Properties development projects."""
from django.db import models
from django.urls import reverse


class Project(models.Model):
    class Status(models.TextChoices):
        ONGOING = 'ongoing', 'Ongoing'
        COMPLETED = 'completed', 'Completed'
        UPCOMING = 'upcoming', 'Upcoming'

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    location = models.CharField(max_length=140)
    status = models.CharField(
        max_length=24,
        choices=Status.choices,
        default=Status.ONGOING,
    )
    short_description = models.CharField(max_length=260)
    overview = models.TextField()
    highlights = models.TextField(help_text='One highlight per line.', blank=True)
    image_path = models.CharField(
        max_length=255,
        help_text='Static image path relative to static/, e.g. images/residential-plot.jpg',
    )
    is_featured = models.BooleanField(default=True)
    is_demo = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['display_order', '-created_at']

    def __str__(self) -> str:
        return f'{self.title} ({self.get_status_display()})'

    def get_absolute_url(self) -> str:
        return reverse('projects:detail', kwargs={'slug': self.slug})

    @property
    def highlights_list(self) -> list[str]:
        return [line.strip() for line in self.highlights.splitlines() if line.strip()]

    @property
    def whatsapp_message(self) -> str:
        return (
            f'Hello Valuable Properties, I would like more details about the '
            f'"{self.title}" project in {self.location}.'
        )
