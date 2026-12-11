"""Management command to seed demonstration properties, projects, and placeholder testimonials."""
from django.core.management.base import BaseCommand

from core.models import Testimonial
from projects.models import Project
from properties.models import Property, PropertyImage


PROPERTIES_DATA = [
    {
        'title': 'Premium Villa',
        'slug': 'premium-villa-anna-nagar',
        'category': Property.Category.VILLA,
        'location': 'Anna Nagar',
        'district': 'Madurai',
        'price_lakhs': '165.00',
        'price_display': '₹1.65 Cr',
        'area_sqft': 2450,
        'area_display': '2,450 sq.ft',
        'bedrooms': 4,
        'bathrooms': 4,
        'facing': 'North Facing',
        'approval_info': 'DTCP & Corporation Approved',
        'status': Property.Status.FOR_SALE,
        'main_image': 'images/villa-exterior.jpg',
        'gallery': [
            ('images/villa-exterior.jpg', 'Front elevation and landscaped driveway'),
            ('images/hero-living-room.jpg', 'Spacious living room with natural light'),
            ('images/independent-home.jpg', 'Private terrace and outdoor lounge'),
            ('images/residential-plot.jpg', 'Wide tree-lined residential avenue'),
        ],
        'overview': (
            'A thoughtfully designed contemporary villa in Anna Nagar, Madurai. '
            'This demonstration listing showcases spacious living areas, refined architectural finishes, '
            'ample natural daylight, and convenient access to schools, hospitals, and commercial corridors.'
        ),
        'key_features': (
            'Prime residential location\n'
            'Modern architecture\n'
            'Spacious bedrooms\n'
            'Covered car parking\n'
            'Good water supply\n'
            'Easy access to schools, hospitals and shops'
        ),
        'map_query': 'Anna Nagar, Madurai, Tamil Nadu',
        'is_featured': True,
    },
    {
        'title': 'DTCP Approved Plot',
        'slug': 'dtcp-approved-plot-othakadai',
        'category': Property.Category.RESIDENTIAL_PLOT,
        'location': 'Othakadai',
        'district': 'Madurai',
        'price_lakhs': '42.00',
        'price_display': '₹42.0 L',
        'area_sqft': 2400,
        'area_display': '2,400 sq.ft',
        'bedrooms': None,
        'bathrooms': None,
        'facing': 'East Facing',
        'approval_info': 'DTCP Approved',
        'status': Property.Status.FOR_SALE,
        'main_image': 'images/residential-plot.jpg',
        'gallery': [
            ('images/residential-plot.jpg', 'Blacktop avenue road and demarcated plots'),
            ('images/farmland-green.jpg', 'Green surroundings near Othakadai'),
            ('images/villa-exterior.jpg', 'Sample residential villa concept'),
        ],
        'overview': (
            'Well-demarcated residential plot in a calm developing corridor near Othakadai, Madurai. '
            'Equipped with wide internal roads, street lighting, and clear title documentation ready for immediate construction.'
        ),
        'key_features': (
            'DTCP approved residential layout\n'
            '30 ft wide blacktop avenue road\n'
            'Clear title & immediate registration\n'
            'Avenue tree plantation & street lights\n'
            'Good groundwater availability\n'
            'Close to Ring Road & Melur Highway'
        ),
        'map_query': 'Othakadai, Madurai, Tamil Nadu',
        'is_featured': True,
    },
    {
        'title': 'Independent Home',
        'slug': 'independent-home-kk-nagar',
        'category': Property.Category.INDEPENDENT_HOME,
        'location': 'K.K. Nagar',
        'district': 'Madurai',
        'price_lakhs': '95.00',
        'price_display': '₹95.0 L',
        'area_sqft': 1500,
        'area_display': '1,500 sq.ft',
        'bedrooms': 3,
        'bathrooms': 3,
        'facing': 'North-East Facing',
        'approval_info': 'Corporation Approved',
        'status': Property.Status.FOR_SALE,
        'main_image': 'images/independent-home.jpg',
        'gallery': [
            ('images/independent-home.jpg', 'Independent home facade and car porch'),
            ('images/hero-living-room.jpg', 'Warm contemporary living interior'),
            ('images/villa-exterior.jpg', 'Evening view and front garden'),
        ],
        'overview': (
            'Ready-to-move 3 BHK independent family home in K.K. Nagar, Madurai. '
            'Features well-ventilated rooms, covered car parking, modular kitchen provisions, '
            'and proximity to leading educational institutions and parks.'
        ),
        'key_features': (
            'Established residential neighbourhood\n'
            '3 spacious bedrooms with attached baths\n'
            'Covered two-car porch\n'
            'Rainwater harvesting & borewell\n'
            'Modular kitchen layout\n'
            'Walking distance to shops & transit'
        ),
        'map_query': 'KK Nagar, Madurai, Tamil Nadu',
        'is_featured': True,
    },
    {
        'title': 'Commercial Space',
        'slug': 'commercial-space-bypass-road',
        'category': Property.Category.COMMERCIAL,
        'location': 'Bypass Road',
        'district': 'Madurai',
        'price_lakhs': '120.00',
        'price_display': '₹1.20 Cr',
        'area_sqft': 3200,
        'area_display': '3,200 sq.ft',
        'bedrooms': None,
        'bathrooms': 2,
        'facing': 'Main Road Facing',
        'approval_info': 'Commercial Zoning Approved',
        'status': Property.Status.AVAILABLE,
        'main_image': 'images/commercial-building.jpg',
        'gallery': [
            ('images/commercial-building.jpg', 'Modern commercial frontage and plaza'),
            ('images/hero-living-room.jpg', 'Interior lounge and reception concept'),
        ],
        'overview': (
            'High-visibility commercial floor space located along Bypass Road, Madurai. '
            'Ideal for corporate offices, showrooms, clinics, or retail establishments seeking strong frontage and dedicated parking.'
        ),
        'key_features': (
            'Direct Bypass Road frontage\n'
            'High footfall commercial corridor\n'
            'Dedicated visitor & staff parking\n'
            'Three-phase power & lift provision\n'
            'Modern glass elevation\n'
            'Flexible open floor plate'
        ),
        'map_query': 'Bypass Road, Madurai, Tamil Nadu',
        'is_featured': False,
    },
    {
        'title': 'Coconut Grove Farmland',
        'slug': 'coconut-grove-farmland-melur-road',
        'category': Property.Category.FARMLAND,
        'location': 'Melur Road',
        'district': 'Madurai',
        'price_lakhs': '38.00',
        'price_display': '₹38.0 L',
        'area_sqft': 21780,
        'area_display': '0.50 Acre',
        'bedrooms': None,
        'bathrooms': None,
        'facing': 'East Facing',
        'approval_info': 'Clear Patta & Chitta',
        'status': Property.Status.AVAILABLE,
        'main_image': 'images/farmland-green.jpg',
        'gallery': [
            ('images/farmland-green.jpg', 'Lush coconut palms and farm access road'),
            ('images/residential-plot.jpg', 'Approach road connectivity'),
        ],
        'overview': (
            'Serene managed farmland parcel along Melur Road with established coconut palms, '
            'rich red-loam soil, and reliable water table—suited for weekend farmstays or long-term land investment.'
        ),
        'key_features': (
            'Yielding coconut trees on site\n'
            'Clear patta & single-owner title\n'
            'Drip irrigation & solar borewell\n'
            'Fenced perimeter with farm gate\n'
            '25 mins from Mattuthavani\n'
            'Ideal for farmhouse or eco-retreat'
        ),
        'map_query': 'Melur Road, Madurai, Tamil Nadu',
        'is_featured': False,
    },
    {
        'title': 'Corner Residential Plot',
        'slug': 'corner-residential-plot-thiruparankundram',
        'category': Property.Category.RESIDENTIAL_PLOT,
        'location': 'Thiruparankundram',
        'district': 'Madurai',
        'price_lakhs': '22.50',
        'price_display': '₹22.5 L',
        'area_sqft': 1350,
        'area_display': '1,350 sq.ft',
        'bedrooms': None,
        'bathrooms': None,
        'facing': 'North-East Corner',
        'approval_info': 'DTCP Approved',
        'status': Property.Status.FOR_SALE,
        'main_image': 'images/residential-plot.jpg',
        'gallery': [
            ('images/residential-plot.jpg', 'Corner plot along landscaped avenue'),
            ('images/independent-home.jpg', 'Potential home elevation'),
        ],
        'overview': (
            'Compact North-East corner plot in a peaceful residential enclave near Thiruparankundram, Madurai. '
            'Excellent connectivity to Tirumangalam Highway and city bus routes.'
        ),
        'key_features': (
            'North-East corner frontage\n'
            'Dual 30 ft & 24 ft road access\n'
            'DTCP & RERA compliant layout\n'
            'Sweet groundwater zone\n'
            'Surrounded by occupied homes\n'
            'Bank loan eligible'
        ),
        'map_query': 'Thiruparankundram, Madurai, Tamil Nadu',
        'is_featured': False,
    },
    {
        'title': 'Garden Duplex Home',
        'slug': 'garden-duplex-home-anna-nagar',
        'category': Property.Category.INDEPENDENT_HOME,
        'location': 'Anna Nagar',
        'district': 'Madurai',
        'price_lakhs': '82.00',
        'price_display': '₹82.0 L',
        'area_sqft': 1680,
        'area_display': '1,680 sq.ft',
        'bedrooms': 3,
        'bathrooms': 3,
        'facing': 'West Facing',
        'approval_info': 'Corporation Approved',
        'status': Property.Status.NEW_LAUNCH,
        'main_image': 'images/independent-home.jpg',
        'gallery': [
            ('images/independent-home.jpg', 'Duplex exterior and private lawn'),
            ('images/hero-living-room.jpg', 'Living and dining area'),
        ],
        'overview': (
            'Contemporary 3 BHK duplex residence in Anna Nagar East, designed for families seeking '
            'privacy, natural ventilation, and close proximity to city amenities.'
        ),
        'key_features': (
            'Double-height living space\n'
            'Private terrace sit-out\n'
            'Teak wood main entrance door\n'
            'Covered parking for 1 SUV\n'
            'Vastu-compliant floor plan\n'
            'Quiet residential street'
        ),
        'map_query': 'Anna Nagar, Madurai, Tamil Nadu',
        'is_featured': False,
    },
    {
        'title': 'Courtyard Luxury Villa',
        'slug': 'courtyard-luxury-villa-kk-nagar',
        'category': Property.Category.VILLA,
        'location': 'K.K. Nagar',
        'district': 'Madurai',
        'price_lakhs': '145.00',
        'price_display': '₹1.45 Cr',
        'area_sqft': 2600,
        'area_display': '2,600 sq.ft',
        'bedrooms': 4,
        'bathrooms': 4,
        'facing': 'East Facing',
        'approval_info': 'Corporation Approved',
        'status': Property.Status.FOR_SALE,
        'main_image': 'images/villa-exterior.jpg',
        'gallery': [
            ('images/villa-exterior.jpg', 'Courtyard villa exterior'),
            ('images/hero-living-room.jpg', 'Sunlit living room interior'),
        ],
        'overview': (
            'Architectural 4 BHK courtyard villa crafted with natural stone, warm timber accents, '
            'and indoor-outdoor living spaces in the heart of K.K. Nagar.'
        ),
        'key_features': (
            'Central landscaped courtyard\n'
            'Italian marble living flooring\n'
            'Home office / study room\n'
            'Solar water heater & inverter backup\n'
            '2-car covered garage\n'
            'Gated compound wall'
        ),
        'map_query': 'KK Nagar, Madurai, Tamil Nadu',
        'is_featured': False,
    },
    {
        'title': 'Organic Mango Estate',
        'slug': 'organic-mango-estate-othakadai',
        'category': Property.Category.FARMLAND,
        'location': 'Othakadai',
        'district': 'Madurai',
        'price_lakhs': '48.00',
        'price_display': '₹48.0 L',
        'area_sqft': 43560,
        'area_display': '1.00 Acre',
        'bedrooms': None,
        'bathrooms': None,
        'facing': 'South Facing',
        'approval_info': 'Clear Patta & Encumbrance',
        'status': Property.Status.AVAILABLE,
        'main_image': 'images/farmland-green.jpg',
        'gallery': [
            ('images/farmland-green.jpg', 'Lush green orchard near Othakadai'),
        ],
        'overview': (
            'One-acre scenic orchard farmland near Othakadai foothills with mature mango and coconut trees, '
            'approachable via a 20 ft panchayat road.'
        ),
        'key_features': (
            '1 full acre fertile agricultural land\n'
            'Foothill views & clean air\n'
            'Electricity connection available\n'
            'Existing farm pond & borewell\n'
            'Clear legal documentation\n'
            'High appreciation corridor'
        ),
        'map_query': 'Othakadai, Madurai, Tamil Nadu',
        'is_featured': False,
    },
    {
        'title': 'Retail & Office Corner Block',
        'slug': 'retail-office-corner-block-anna-nagar',
        'category': Property.Category.COMMERCIAL,
        'location': 'Anna Nagar',
        'district': 'Madurai',
        'price_lakhs': '98.00',
        'price_display': '₹98.0 L',
        'area_sqft': 2100,
        'area_display': '2,100 sq.ft',
        'bedrooms': None,
        'bathrooms': 2,
        'facing': 'Corner Road Facing',
        'approval_info': 'Corporation Commercial Approved',
        'status': Property.Status.FOR_SALE,
        'main_image': 'images/commercial-building.jpg',
        'gallery': [
            ('images/commercial-building.jpg', 'Corner retail and office elevation'),
        ],
        'overview': (
            'Well-positioned commercial building unit in Anna Nagar suited for boutique offices, '
            'diagnostic centres, banks, or retail showrooms.'
        ),
        'key_features': (
            'Prime 80-ft road intersection\n'
            'Ready commercial occupancy\n'
            'Ample street & basement parking\n'
            'Strong rental yield potential\n'
            'Modern glass & stone facade'
        ),
        'map_query': 'Anna Nagar, Madurai, Tamil Nadu',
        'is_featured': False,
    },
]

PROJECTS_DATA = [
    {
        'title': 'Valuable Township',
        'slug': 'valuable-township',
        'location': 'Othakadai, Madurai',
        'status': Project.Status.ONGOING,
        'short_description': 'A well-planned residential community with modern infrastructure.',
        'overview': (
            'Valuable Township is a thoughtfully master-planned residential plotted development in Othakadai, Madurai. '
            'Designed with wide blacktop avenues, underground drainage provisions, landscaped parks, and secure entry gates, '
            'it provides a serene setting for building custom family homes.'
        ),
        'highlights': (
            'DTCP approved gated layout\n'
            '40 ft & 30 ft blacktop internal roads\n'
            'Children play park & walking track\n'
            '24/7 security entrance arch\n'
            'Avenue trees & LED street lighting'
        ),
        'image_path': 'images/residential-plot.jpg',
        'is_featured': True,
        'display_order': 1,
    },
    {
        'title': 'Valuable Green Valley',
        'slug': 'valuable-green-valley',
        'location': 'Thiruparankundram, Madurai',
        'status': Project.Status.COMPLETED,
        'short_description': 'Premium plots with excellent connectivity.',
        'overview': (
            'Completed residential layout near Thiruparankundram offering clear-title plots with '
            'established civic infrastructure, sweet groundwater, and seamless connectivity to Madurai city.'
        ),
        'highlights': (
            '100% infrastructure completed\n'
            'Immediate house construction ready\n'
            'Compound wall around entire layout\n'
            'Close to schools & railway station'
        ),
        'image_path': 'images/farmland-green.jpg',
        'is_featured': True,
        'display_order': 2,
    },
    {
        'title': 'Valuable Enclave',
        'slug': 'valuable-enclave',
        'location': 'K.K. Nagar, Madurai',
        'status': Project.Status.UPCOMING,
        'short_description': 'A modern plot development in a prime location.',
        'overview': (
            'An upcoming boutique residential enclave in K.K. Nagar featuring limited-edition villa plots '
            'and custom contemporary residences tailored for discerning families in Madurai.'
        ),
        'highlights': (
            'Prime urban neighbourhood\n'
            'Limited low-density plots\n'
            'Underground power & water lines\n'
            'Pre-launch enquiries open'
        ),
        'image_path': 'images/villa-exterior.jpg',
        'is_featured': True,
        'display_order': 3,
    },
    {
        'title': 'Valuable Vista Homes',
        'slug': 'valuable-vista-homes',
        'location': 'Anna Nagar, Madurai',
        'status': Project.Status.ONGOING,
        'short_description': 'Curated independent residences designed for sunlit living.',
        'overview': (
            'A collection of modern independent 3 & 4 BHK homes in Anna Nagar crafted with '
            'natural materials, spacious balconies, and enduring build quality.'
        ),
        'highlights': (
            'Customisable interior finishes\n'
            'Covered parking & private terrace\n'
            'Vastu-aligned layouts\n'
            'Prime city accessibility'
        ),
        'image_path': 'images/independent-home.jpg',
        'is_featured': False,
        'display_order': 4,
    },
    {
        'title': 'Valuable Business Square',
        'slug': 'valuable-business-square',
        'location': 'Bypass Road, Madurai',
        'status': Project.Status.COMPLETED,
        'short_description': 'Contemporary commercial spaces along Madurai Bypass Road.',
        'overview': (
            'Modern commercial development offering adaptable retail showrooms and corporate offices '
            'with high visibility and dedicated parking bays.'
        ),
        'highlights': (
            'Main arterial road frontage\n'
            'High-speed elevator & power backup\n'
            'Dedicated visitor parking'
        ),
        'image_path': 'images/commercial-building.jpg',
        'is_featured': False,
        'display_order': 5,
    },
    {
        'title': 'Valuable Palm Meadows',
        'slug': 'valuable-palm-meadows',
        'location': 'Melur Road, Madurai',
        'status': Project.Status.UPCOMING,
        'short_description': 'Managed green farmland plots for serene weekend retreats.',
        'overview': (
            'Upcoming managed farmland community along Melur Road combining lush coconut plantations, '
            'internal farm trails, and organic soil care.'
        ),
        'highlights': (
            '1/4 acre and 1/2 acre farm plots\n'
            'Drip irrigation infrastructure\n'
            'Gated perimeter security'
        ),
        'image_path': 'images/farmland-green.jpg',
        'is_featured': False,
        'display_order': 6,
    },
]

TESTIMONIALS_DATA = [
    {
        'quote': 'The team was very helpful and transparent throughout the process. Highly recommended!',
        'author_name': 'Ramesh Kumar',
        'author_location': 'Madurai',
        'is_placeholder': True,
        'display_order': 1,
    },
    {
        'quote': 'They took time to understand our family requirements and guided us smoothly through documentation and site visits.',
        'author_name': 'Lakshmi Narayanan',
        'author_location': 'Anna Nagar, Madurai',
        'is_placeholder': True,
        'display_order': 2,
    },
    {
        'quote': 'Clear communication, honest local market insights, and prompt support on WhatsApp from start to finish.',
        'author_name': 'Senthil Murugan',
        'author_location': 'K.K. Nagar, Madurai',
        'is_placeholder': True,
        'display_order': 3,
    },
]


class Command(BaseCommand):
    help = 'Seeds demonstration properties, projects, and illustrative testimonials.'

    def handle(self, *args, **options):
        for item in PROPERTIES_DATA:
            gallery = item['gallery']
            defaults = {k: v for k, v in item.items() if k not in ('slug', 'gallery')}
            prop, _ = Property.objects.update_or_create(
                slug=item['slug'],
                defaults=defaults,
            )
            prop.gallery_images.all().delete()
            for idx, (img_path, caption) in enumerate(gallery):
                PropertyImage.objects.create(
                    property=prop,
                    image_path=img_path,
                    caption=caption,
                    display_order=idx,
                )

        for item in PROJECTS_DATA:
            defaults = {k: v for k, v in item.items() if k != 'slug'}
            Project.objects.update_or_create(slug=item['slug'], defaults=defaults)

        Testimonial.objects.all().delete()
        for t in TESTIMONIALS_DATA:
            Testimonial.objects.create(**t)

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded {Property.objects.count()} properties, '
                f'{Project.objects.count()} projects, and '
                f'{Testimonial.objects.count()} illustrative testimonials.'
            )
        )
