from django.db import models

class Role(models.TextChoices):
    student = "s", 'Студент'
    teacher = "t", 'Преподаватель'