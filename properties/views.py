"""Views for Properties listing and Property details pages."""
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render

from enquiries.forms import EnquiryForm
from .models import Property


LOCATIONS_ORDER = [
    'Anna Nagar',
    'K.K. Nagar',
    'Othakadai',
    'Thiruparankundram',
    'Bypass Road',
    'Melur Road',
]

BUDGET_CHOICES = [
    ('below_25', 'Below ₹25 L'),
    ('25_50', '₹25 L – ₹50 L'),
    ('50_100', '₹50 L – ₹1 Cr'),
    ('above_100', 'Above ₹1 Cr'),
]


def property_list(request):
    queryset = Property.objects.all()

    # Collect multi-value or single-value filters from query params
    selected_types = [t for t in request.GET.getlist('property_type') if t]
    selected_locations = [loc for loc in request.GET.getlist('location') if loc and loc != 'Madurai']
    selected_budget = request.GET.get('budget', '').strip()
    selected_bedrooms = request.GET.get('bedrooms', '').strip()
    selected_area = request.GET.get('area', '').strip()
    sort_by = request.GET.get('sort', 'latest').strip()

    if selected_types:
        queryset = queryset.filter(category__in=selected_types)

    if selected_locations:
        loc_q = Q()
        for loc in selected_locations:
            loc_q |= Q(location__icontains=loc)
        queryset = queryset.filter(loc_q)

    if selected_budget == 'below_25':
        queryset = queryset.filter(price_lakhs__lt=25)
    elif selected_budget == '25_50':
        queryset = queryset.filter(price_lakhs__gte=25, price_lakhs__lte=50)
    elif selected_budget == '50_100':
        queryset = queryset.filter(price_lakhs__gt=50, price_lakhs__lte=100)
    elif selected_budget == 'above_100':
        queryset = queryset.filter(price_lakhs__gt=100)

    if selected_bedrooms == '2':
        queryset = queryset.filter(bedrooms=2)
    elif selected_bedrooms == '3':
        queryset = queryset.filter(bedrooms=3)
    elif selected_bedrooms == '4':
        queryset = queryset.filter(bedrooms__gte=4)

    if selected_area == 'under_1500':
        queryset = queryset.filter(area_sqft__lt=1500)
    elif selected_area == '1500_2500':
        queryset = queryset.filter(area_sqft__gte=1500, area_sqft__lte=2500)
    elif selected_area == 'above_2500':
        queryset = queryset.filter(area_sqft__gt=2500)

    if sort_by == 'price_asc':
        queryset = queryset.order_by('price_lakhs', '-created_at')
    elif sort_by == 'price_desc':
        queryset = queryset.order_by('-price_lakhs', '-created_at')
    else:
        queryset = queryset.order_by('-is_featured', '-created_at')

    # Compute sidebar counts across all properties
    all_props = Property.objects.all()
    type_counts_raw = dict(
        all_props.values_list('category').annotate(total=Count('id'))
    )
    category_filters = [
        {
            'value': val,
            'label': label,
            'count': type_counts_raw.get(val, 0),
        }
        for val, label in Property.Category.choices
    ]

    location_filters = [
        {
            'value': loc,
            'label': loc,
            'count': all_props.filter(location__icontains=loc).count(),
        }
        for loc in LOCATIONS_ORDER
    ]

    paginator = Paginator(queryset, 4)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Preserve query params without page for pagination links
    query_params = request.GET.copy()
    if 'page' in query_params:
        query_params.pop('page')
    querystring = query_params.urlencode()

    context = {
        'active_nav': 'properties',
        'page_obj': page_obj,
        'total_count': paginator.count,
        'category_filters': category_filters,
        'location_filters': location_filters,
        'budget_choices': BUDGET_CHOICES,
        'selected_types': selected_types,
        'selected_locations': selected_locations,
        'selected_budget': selected_budget,
        'selected_bedrooms': selected_bedrooms,
        'selected_area': selected_area,
        'sort_by': sort_by,
        'querystring': querystring,
        'has_active_filters': bool(
            selected_types or selected_locations or selected_budget or selected_bedrooms or selected_area
        ),
    }
    return render(request, 'properties/list.html', context)


def property_detail(request, slug):
    prop = get_object_or_404(Property, slug=slug)
    gallery = list(prop.gallery_images.all())
    gallery_paths = [prop.main_image] + [
        img.image_path for img in gallery if img.image_path != prop.main_image
    ]

    enquiry_submitted = False
    if request.method == 'POST':
        form = EnquiryForm(request.POST)
        if form.is_valid():
            enquiry = form.save(commit=False)
            enquiry.property_ref = prop
            enquiry.source_page = f'property_detail:{prop.slug}'
            if not enquiry.interest:
                enquiry.interest = f'Enquiry: {prop.title}'
            enquiry.save()
            enquiry_submitted = True
            form = EnquiryForm(
                initial={
                    'interest': f'Buy {prop.title}',
                }
            )
    else:
        form = EnquiryForm(
            initial={
                'interest': f'Buy {prop.title}',
            }
        )

    related_properties = Property.objects.exclude(pk=prop.pk).filter(
        Q(category=prop.category) | Q(location=prop.location)
    )[:3]

    context = {
        'active_nav': 'properties',
        'property': prop,
        'gallery_paths': gallery_paths,
        'form': form,
        'enquiry_submitted': enquiry_submitted,
        'related_properties': related_properties,
    }
    return render(request, 'properties/detail.html', context)
