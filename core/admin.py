from django.contrib import admin
from .models import Testimonial


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('author_name', 'author_location', 'is_placeholder', 'display_order')
    list_filter = ('is_placeholder',)
