from django.db import models
from django.core.exceptions import ValidationError
from employees.models import EmployeeProfile, EmployeeSkill


def validate_workplace_neighbors(workplace):
    """
    Валидатор, который не позволяет тестировщикам и разработчикам
    быть за соседними столами
    """
    if not workplace.employee:
        return


    employee_skills = workplace.employee.employeeskill_set.all()
    skill_names = [skill.skill.name.lower() for skill in employee_skills]

    is_tester = any('test' in name or 'qa' in name for name in skill_names)
    is_developer = any(
        'dev' in name or 'разраб' in name or 'backend' in name or 'frontend' in name for name in skill_names)

    if not (is_tester or is_developer):
        return


    desk_number = int(workplace.desk_number)
    prev_desk = str(desk_number - 1)
    next_desk = str(desk_number + 1)


    neighbor_workplaces = Workplace.objects.filter(
        desk_number__in=[prev_desk, next_desk]
    ).exclude(id=workplace.id)

    for neighbor in neighbor_workplaces:
        if neighbor.employee:
            neighbor_skills = neighbor.employee.employeeskill_set.all()
            neighbor_skill_names = [skill.skill.name.lower() for skill in neighbor_skills]

            neighbor_is_tester = any('test' in name or 'qa' in name for name in neighbor_skill_names)
            neighbor_is_developer = any(
                'dev' in name or 'разраб' in name or 'backend' in name or 'frontend' in name for name in
                neighbor_skill_names)

            if (is_tester and neighbor_is_developer) or (is_developer and neighbor_is_tester):
                raise ValidationError(
                    f"Тестировщики и разработчики не могут работать за соседними столами. "
                    f"Стол {neighbor.desk_number} занят {'тестировщиком' if neighbor_is_tester else 'разработчиком'}."
                )


class Workplace(models.Model):
    desk_number = models.CharField(
        max_length=50, unique=True, verbose_name="Номер стола"
    )
    description = models.TextField(blank=True, verbose_name="Дополнительная информация")
    employee = models.OneToOneField(
        EmployeeProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Сотрудник",
        related_name="workplace",
    )

    class Meta:
        verbose_name = "Рабочее место"
        verbose_name_plural = "Рабочие места"

    def clean(self):
        super().clean()
        validate_workplace_neighbors(self)

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        if self.employee:
            return f"Стол {self.desk_number} - {self.employee.get_full_name()}"
        return f"Стол {self.desk_number} (свободен)"