"""Models for Valuable Properties real estate listings."""
from django.db import models
from django.urls import reverse


class Property(models.Model):
    class Category(models.TextChoices):
        RESIDENTIAL_PLOT = 'residential_plot', 'Residential Plot'
        VILLA = 'villa', 'Villa'
        INDEPENDENT_HOME = 'independent_home', 'Independent Home'
        FARMLAND = 'farmland', 'Farmland'
        COMMERCIAL = 'commercial', 'Commercial'

    class Status(models.TextChoices):
        FOR_SALE = 'For Sale', 'For Sale'
        AVAILABLE = 'Available', 'Available'
        NEW_LAUNCH = 'New Launch', 'New Launch'

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    category = models.CharField(
        max_length=32,
        choices=Category.choices,
        default=Category.RESIDENTIAL_PLOT,
    )
    location = models.CharField(max_length=120)
    district = models.CharField(max_length=80, default='Madurai')
    price_lakhs = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text='Numeric price in Lakhs INR for filtering and sorting.',
    )
    price_display = models.CharField(max_length=40, help_text='e.g. ₹1.65 Cr or ₹42.0 L')
    area_sqft = models.PositiveIntegerField(help_text='Area in sq.ft for numeric filtering.')
    area_display = models.CharField(max_length=60, help_text='e.g. 2,450 sq.ft or 1.5 Acres')
    bedrooms = models.PositiveSmallIntegerField(null=True, blank=True)
    bathrooms = models.PositiveSmallIntegerField(null=True, blank=True)
    facing = models.CharField(max_length=40, blank=True)
    approval_info = models.CharField(max_length=80, blank=True)
    status = models.CharField(max_length=32, choices=Status.choices, default=Status.FOR_SALE)
    main_image = models.CharField(
        max_length=255,
        help_text='Static image path relative to static/, e.g. images/villa-exterior.jpg',
    )
    overview = models.TextField()
    key_features = models.TextField(help_text='One feature per line.')
    map_query = models.CharField(max_length=200, default='Anna Nagar, Madurai, Tamil Nadu')
    is_featured = models.BooleanField(default=False)
    is_demo = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_featured', '-created_at']
        verbose_name_plural = 'Properties'

    def __str__(self) -> str:
        return f'{self.title} ({self.location})'

    def get_absolute_url(self) -> str:
        return reverse('properties:detail', kwargs={'slug': self.slug})

    @property
    def features_list(self) -> list[str]:
        return [line.strip() for line in self.key_features.splitlines() if line.strip()]

    @property
    def spec_items(self) -> list[dict[str, str]]:
        """Return only specifications relevant to this property type."""
        items: list[dict[str, str]] = []
        if self.bedrooms:
            items.append({
                'icon': 'bed',
                'value': f'{self.bedrooms} BHK',
                'label': 'Bedrooms',
            })
        if self.bathrooms:
            items.append({
                'icon': 'bath',
                'value': str(self.bathrooms),
                'label': 'Bathrooms',
            })
        items.append({
            'icon': 'area',
            'value': self.area_display,
            'label': 'Built-up Area' if self.bedrooms else 'Total Area',
        })
        if self.facing and not self.bedrooms:
            items.append({
                'icon': 'compass',
                'value': self.facing,
                'label': 'Facing',
            })
        if self.approval_info and not self.bedrooms:
            items.append({
                'icon': 'shield',
                'value': self.approval_info,
                'label': 'Approval',
            })
        items.append({
            'icon': 'home',
            'value': self.get_category_display(),
            'label': 'Property Type',
        })
        return items[:4]

    @property
    def whatsapp_message(self) -> str:
        return (
            f'Hello Valuable Properties, I would like to enquire about '
            f'"{self.title}" in {self.location}, {self.district} ({self.price_display}).'
        )


class PropertyImage(models.Model):
    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name='gallery_images',
    )
    image_path = models.CharField(max_length=255)
    caption = models.CharField(max_length=140, blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'id']

    def __str__(self) -> str:
        return f'{self.property.title} — Image {self.display_order}'
