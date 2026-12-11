"""Enquiry model for persisting buyer and seller leads in Django."""
from django.db import models
from properties.models import Property


class Enquiry(models.Model):
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=25)
    interest = models.CharField(max_length=160, default='Buy a Property')
    message = models.TextField(blank=True)
    property_ref = models.ForeignKey(
        Property,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='enquiries',
    )
    source_page = models.CharField(max_length=100, default='contact')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Enquiries'

    def __str__(self) -> str:
        return f'{self.name} ({self.phone}) — {self.interest}'
