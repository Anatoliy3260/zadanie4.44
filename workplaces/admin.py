from django.contrib import admin
from .models import Workplace


@admin.register(Workplace)
class WorkplaceAdmin(admin.ModelAdmin):
    list_display = ("desk_number", "get_employee_name", "description")
    list_filter = ("desk_number",)
    search_fields = ("desk_number", "employee__user__first_name", "employee__user__last_name")

    def get_employee_name(self, obj):
        if obj.employee:
            return obj.employee.get_full_name()
        return "Свободно"

    get_employee_name.short_description = "Сотрудник"