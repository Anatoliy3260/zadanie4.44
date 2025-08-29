from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from .models import EmployeeProfile


def home(request):
    total_employees = EmployeeProfile.objects.count()
    latest_employees = EmployeeProfile.objects.select_related('user') \
                           .prefetch_related('images') \
                           .order_by('-hire_date')[:4]

    return render(request, 'employees/home.html', {
        'total_employees': total_employees,
        'employees': latest_employees
    })


def employee_list(request):
    employees_list = EmployeeProfile.objects.select_related('user') \
        .prefetch_related('images') \
        .order_by('-hire_date')

    paginator = Paginator(employees_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'employees/employee_list.html', {
        'page_obj': page_obj
    })


@login_required
def employee_detail(request, username):
    employee = get_object_or_404(
        EmployeeProfile,
        user__username=username
    )
    skills = employee.employeeskill_set.select_related('skill').all()
    images = employee.images.all().order_by('order')
    main_image = images.first() if images else None
    other_images = images[1:] if images else []

    workplace = getattr(employee, 'workplace', None)

    return render(request, 'employees/employee_detail.html', {
        'employee': employee,
        'skills': skills,
        'main_image': main_image,
        'other_images': other_images,
        'workplace': workplace,
        'work_experience_days': employee.get_work_experience_days()
    })