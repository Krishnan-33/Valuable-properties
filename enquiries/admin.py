from django.contrib import admin
from .models import Enquiry


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'interest', 'property_ref', 'source_page', 'created_at')
    list_filter = ('source_page', 'created_at')
    search_fields = ('name', 'phone', 'interest', 'message')
    readonly_fields = ('created_at',)
