"""Views for Our Projects listing and individual project details."""
from django.shortcuts import get_object_or_404, render

from enquiries.forms import EnquiryForm
from .models import Project


def project_list(request):
    status_filter = request.GET.get('status', 'all').strip().lower()
    valid_statuses = {choice[0] for choice in Project.Status.choices}

    projects_qs = Project.objects.all()
    if status_filter in valid_statuses:
        projects_qs = projects_qs.filter(status=status_filter)
    else:
        status_filter = 'all'

    context = {
        'active_nav': 'projects',
        'projects': projects_qs,
        'status_filter': status_filter,
        'all_count': Project.objects.count(),
        'ongoing_count': Project.objects.filter(status=Project.Status.ONGOING).count(),
        'completed_count': Project.objects.filter(status=Project.Status.COMPLETED).count(),
        'upcoming_count': Project.objects.filter(status=Project.Status.UPCOMING).count(),
    }
    return render(request, 'projects/list.html', context)


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug)
    enquiry_submitted = False

    if request.method == 'POST':
        form = EnquiryForm(request.POST)
        if form.is_valid():
            enquiry = form.save(commit=False)
            enquiry.source_page = f'project_detail:{project.slug}'
            if not enquiry.interest:
                enquiry.interest = f'Project: {project.title}'
            enquiry.save()
            enquiry_submitted = True
            form = EnquiryForm(initial={'interest': f'Project: {project.title}'})
    else:
        form = EnquiryForm(initial={'interest': f'Project: {project.title}'})

    other_projects = Project.objects.exclude(pk=project.pk)[:3]

    context = {
        'active_nav': 'projects',
        'project': project,
        'form': form,
        'enquiry_submitted': enquiry_submitted,
        'other_projects': other_projects,
    }
    return render(request, 'projects/detail.html', context)
