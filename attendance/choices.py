from django.db import models

class Role(models.TextChoices):
    STUDENT = "s", 'Студент'
    TEACHER = "t", 'Преподаватель'