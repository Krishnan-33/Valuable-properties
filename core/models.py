"""Models for core site content such as illustrative testimonials."""
from django.db import models


class Testimonial(models.Model):
    quote = models.TextField()
    author_name = models.CharField(max_length=100)
    author_location = models.CharField(max_length=100, default='Madurai')
    is_placeholder = models.BooleanField(
        default=True,
        help_text='Marks illustrative placeholder feedback when real client quotes are not supplied.',
    )
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'id']

    def __str__(self) -> str:
        return f'{self.author_name} ({self.author_location})'
