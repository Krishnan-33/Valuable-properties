"""Automated tests for Valuable Properties pages, filters, and enquiry workflows."""
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from enquiries.models import Enquiry
from projects.models import Project
from properties.models import Property


class ValuablePropertiesTestSuite(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo_data')

    def test_all_primary_pages_render(self):
        pages = [
            (reverse('core:home'), 'Find a place that feels like yours.'),
            (reverse('core:about'), 'Our Story'),
            (reverse('properties:list'), 'Properties Found'),
            (reverse('projects:list'), 'Our Projects'),
            (reverse('enquiries:contact'), 'Send Us an Enquiry'),
        ]
        for url, expected_text in pages:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, expected_text)
            self.assertContains(response, 'logo.png')

    def test_property_filters_and_sorting(self):
        response = self.client.get(reverse('properties:list'), {
            'property_type': 'villa',
            'location': 'Anna Nagar',
            'budget': 'above_100',
            'sort': 'price_desc',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Premium Villa')
        self.assertNotContains(response, 'DTCP Approved Plot')

    def test_property_detail_and_enquiry_persistence(self):
        prop = Property.objects.get(slug='premium-villa-anna-nagar')
        url = reverse('properties:detail', kwargs={'slug': prop.slug})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '4 BHK')
        self.assertContains(response, 'Chat on WhatsApp')

        post_resp = self.client.post(url, {
            'name': 'Karthik Raja',
            'phone': '+91 98765 11223',
            'interest': f'Buy {prop.title}',
            'message': 'Interested in site visit this Saturday.',
            'website': '',
        })
        self.assertEqual(post_resp.status_code, 200)
        self.assertTrue(
            Enquiry.objects.filter(name='Karthik Raja', property_ref=prop).exists()
        )

    def test_project_tabs_and_detail(self):
        response = self.client.get(reverse('projects:list'), {'status': 'ongoing'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Valuable Township')

        project = Project.objects.get(slug='valuable-township')
        detail_resp = self.client.get(reverse('projects:detail', kwargs={'slug': project.slug}))
        self.assertEqual(detail_resp.status_code, 200)
        self.assertContains(detail_resp, 'Development Highlights')

    def test_contact_form_validation_and_honeypot(self):
        url = reverse('enquiries:contact')
        # Invalid phone
        bad_resp = self.client.post(url, {
            'name': 'Arun',
            'phone': '123',
            'interest': 'Buy a Property',
            'website': '',
        })
        self.assertEqual(bad_resp.status_code, 200)
        self.assertFalse(Enquiry.objects.filter(name='Arun').exists())

        # Honeypot spam blocked
        spam_resp = self.client.post(url, {
            'name': 'Spam Bot',
            'phone': '9876543210',
            'interest': 'Buy a Property',
            'website': 'http://spam.example.com',
        })
        self.assertEqual(spam_resp.status_code, 200)
        self.assertFalse(Enquiry.objects.filter(name='Spam Bot').exists())

        # Valid AJAX enquiry
        good_resp = self.client.post(
            url,
            {
                'name': 'Meenakshi Sundaram',
                'phone': '9876543210',
                'interest': 'Sell a Property',
                'message': 'Selling 2400 sqft plot in K.K. Nagar.',
                'website': '',
            },
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(good_resp.status_code, 200)
        self.assertTrue(Enquiry.objects.filter(name='Meenakshi Sundaram').exists())
