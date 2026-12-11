"""Django forms for property and contact enquiries with validation and spam protection."""
import re
from django import forms
from .models import Enquiry


INTEREST_CHOICES = [
    ('Buy a Property', 'Buy a Property'),
    ('Sell a Property', 'Sell a Property'),
    ('Residential Plots', 'Residential Plots'),
    ('Homes & Villas', 'Homes & Villas'),
    ('Farmlands', 'Farmlands'),
    ('Commercial Properties', 'Commercial Properties'),
    ('General Enquiry', 'General Enquiry'),
]


class EnquiryForm(forms.ModelForm):
    # Honeypot anti-spam field (must remain blank)
    website = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'tabindex': '-1',
            'autocomplete': 'off',
            'aria-hidden': 'true',
            'class': 'hp-field',
        }),
        label='',
    )

    class Meta:
        model = Enquiry
        fields = ['name', 'phone', 'interest', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Your full name',
                'autocomplete': 'name',
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': '+91 98765 43210',
                'autocomplete': 'tel',
                'inputmode': 'tel',
            }),
            'interest': forms.TextInput(attrs={
                'placeholder': 'Buy a Property',
            }),
            'message': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Tell us more about your requirement...',
            }),
        }

    def clean_name(self) -> str:
        name = (self.cleaned_data.get('name') or '').strip()
        if len(name) < 2:
            raise forms.ValidationError('Please enter your full name (at least 2 characters).')
        return name

    def clean_phone(self) -> str:
        raw = (self.cleaned_data.get('phone') or '').strip()
        digits = re.sub(r'\D', '', raw)
        if len(digits) < 10 or len(digits) > 15:
            raise forms.ValidationError('Please enter a valid 10-digit phone or WhatsApp number.')
        return raw

    def clean_interest(self) -> str:
        interest = (self.cleaned_data.get('interest') or '').strip()
        return interest or 'Buy a Property'

    def clean_website(self) -> str:
        val = self.cleaned_data.get('website', '')
        if val:
            raise forms.ValidationError('Automated submission detected.')
        return val
