"""Global template context processor for company contact and navigation info."""
from django.conf import settings


def company_context(request):
    return {
        'company': settings.COMPANY_INFO,
    }
