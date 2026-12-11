from django.contrib import admin
from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'location', 'status', 'is_featured', 'is_demo', 'display_order')
    list_filter = ('status', 'is_featured', 'is_demo')
    search_fields = ('title', 'location', 'short_description')
    prepopulated_fields = {'slug': ('title',)}
