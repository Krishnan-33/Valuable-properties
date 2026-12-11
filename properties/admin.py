from django.contrib import admin
from .models import Property, PropertyImage


class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 1


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'category',
        'location',
        'price_display',
        'area_display',
        'status',
        'is_featured',
        'is_demo',
    )
    list_filter = ('category', 'location', 'status', 'is_featured', 'is_demo')
    search_fields = ('title', 'location', 'overview')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [PropertyImageInline]
