"""Core views for Homepage and About Us pages."""
from django.shortcuts import render

from enquiries.forms import EnquiryForm
from projects.models import Project
from properties.models import Property
from .models import Testimonial


def home(request):
    featured_properties = Property.objects.filter(is_featured=True).order_by('id')[:3]
    if not featured_properties:
        featured_properties = Property.objects.all().order_by('id')[:3]

    featured_projects = Project.objects.filter(is_featured=True)[:3]
    if not featured_projects:
        featured_projects = Project.objects.all()[:3]

    testimonials = Testimonial.objects.all()

    categories = [
        {
            'slug': 'residential_plot',
            'title': 'Residential Plots',
            'subtitle': 'Build your dream home',
            'icon': 'plot',
        },
        {
            'slug': 'farmland',
            'title': 'Farmlands',
            'subtitle': 'Invest in green spaces',
            'icon': 'farmland',
        },
        {
            'slug': 'independent_home',
            'title': 'Homes',
            'subtitle': 'Ready to move homes',
            'icon': 'home',
        },
        {
            'slug': 'commercial',
            'title': 'Commercial',
            'subtitle': 'Business & investment',
            'icon': 'commercial',
        },
    ]

    context = {
        'active_nav': 'home',
        'featured_properties': featured_properties,
        'featured_projects': featured_projects,
        'testimonials': testimonials,
        'categories': categories,
        'quick_form': EnquiryForm(),
        'enquiry_status': request.GET.get('enquiry', ''),
    }
    return render(request, 'core/home.html', context)


def about(request):
    values = [
        {
            'title': 'Trust',
            'description': 'Transparent and reliable dealings',
            'icon': 'shield',
        },
        {
            'title': 'Customer Focus',
            'description': 'Your goals are our priority',
            'icon': 'heart',
        },
        {
            'title': 'Local Expertise',
            'description': 'In-depth knowledge of Madurai real estate',
            'icon': 'map',
        },
        {
            'title': 'Long-term Support',
            'description': 'Guidance beyond the transaction',
            'icon': 'handshake',
        },
    ]
    context = {
        'active_nav': 'about',
        'values': values,
    }
    return render(request, 'core/about.html', context)
