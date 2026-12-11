"""Views for Contact Us and quick footer/AJAX enquiry submissions."""
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .forms import INTEREST_CHOICES, EnquiryForm


def contact(request):
    initial_interest = request.GET.get('interest', 'Buy a Property').strip()
    if initial_interest.lower() == 'sell':
        initial_interest = 'Sell a Property'

    submitted = False
    if request.method == 'POST':
        form = EnquiryForm(request.POST)
        if form.is_valid():
            enquiry = form.save(commit=False)
            enquiry.source_page = request.POST.get('source_page', 'contact')
            enquiry.save()
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'ok': True,
                    'message': 'Thank you! Your enquiry has been received. Our Madurai team will reach out shortly.',
                })
            submitted = True
            form = EnquiryForm(initial={'interest': 'Buy a Property'})
        else:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'ok': False,
                    'errors': form.errors,
                }, status=400)
    else:
        form = EnquiryForm(initial={'interest': initial_interest})

    context = {
        'active_nav': 'contact',
        'form': form,
        'interest_choices': [c[0] for c in INTEREST_CHOICES],
        'selected_interest': initial_interest,
        'submitted': submitted,
    }
    return render(request, 'enquiries/contact.html', context)


@require_POST
def quick_enquiry(request):
    """Handle homepage footer quick enquiry form and return JSON or redirect."""
    form = EnquiryForm(request.POST)
    if form.is_valid():
        enquiry = form.save(commit=False)
        enquiry.source_page = request.POST.get('source_page', 'home_footer')
        enquiry.save()
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'ok': True,
                'message': 'Thank you! Our team will contact you shortly.',
            })
        return redirect('/?enquiry=success#footer-enquiry')

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'ok': False,
            'errors': form.errors,
        }, status=400)
    return redirect('/?enquiry=error#footer-enquiry')
