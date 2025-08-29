from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import EmployeeProfile, Skill, EmployeeSkill, EmployeeImage


class EmployeeImageInline(admin.TabularInline):
    model = EmployeeImage
    extra = 1
    verbose_name = "Изображение"
    verbose_name_plural = "Галерея изображений"


class EmployeeSkillInline(admin.TabularInline):
    model = EmployeeSkill
    extra = 1
    verbose_name = "Навык"
    verbose_name_plural = "Навыки"


class EmployeeProfileInline(admin.StackedInline):
    model = EmployeeProfile
    can_delete = False
    verbose_name_plural = "Профиль сотрудника"
    fk_name = "user"
    inlines = [EmployeeSkillInline, EmployeeImageInline]


class CustomUserAdmin(UserAdmin):
    inlines = [EmployeeProfileInline]
    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "get_middle_name",
        "get_gender",
        "is_staff",
    )
    list_filter = ("employeeprofile__gender", "is_staff", "is_superuser")

    def get_middle_name(self, obj):
        return obj.employeeprofile.middle_name if hasattr(obj, "employeeprofile") else ""

    get_middle_name.short_description = "Отчество"

    def get_gender(self, obj):
        if hasattr(obj, "employeeprofile"):
            return obj.employeeprofile.get_gender_display()
        return ""

    get_gender.short_description = "Пол"

    def get_inline_instances(self, request, obj=None):
        if not obj:
            return list()
        return super().get_inline_instances(request, obj)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name",)
    list_filter = ("name",)


@admin.register(EmployeeSkill)
class EmployeeSkillAdmin(admin.ModelAdmin):
    list_display = ("employee", "skill", "proficiency_level")
    list_filter = ("skill", "proficiency_level")
    search_fields = ("employee__user__first_name", "employee__user__last_name", "skill__name")


@admin.register(EmployeeImage)
class EmployeeImageAdmin(admin.ModelAdmin):
    list_display = ("employee", "image", "order", "created_at")
    list_filter = ("employee",)
    search_fields = ("employee__user__first_name", "employee__user__last_name")


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = ("get_full_name", "gender", "get_skills")
    list_filter = ("gender",)
    search_fields = ("user__first_name", "user__last_name", "user__username")
    inlines = [EmployeeSkillInline, EmployeeImageInline]

    def get_full_name(self, obj):
        return obj.get_full_name()

    get_full_name.short_description = "ФИО"

    def get_skills(self, obj):
        skills = obj.employeeskill_set.all()[:3]
        return ", ".join([f"{skill.skill.name}({skill.proficiency_level})" for skill in skills])

    get_skills.short_description = "Навыки"


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)