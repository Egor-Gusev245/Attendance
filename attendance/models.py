from django.db import models
from attendance.choices import Role

class Group(models.Model):
    name = models.CharField(max_length = 10)

    def __str__(self):
        return self.name

class Users(models.Model):
    name = models.CharField(max_length = 100)
    role = models.CharField(max_length = 1,
                            choices=Role.choices,
                            default=Role.STUDENT)
    login = models.CharField(max_length = 20)
    password = models.CharField(max_length = 128)
    group = models.ForeignKey(Group, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return self.name

class Attendance(models.Model):
    lesson = models.CharField(max_length = 10)
    student = models.ForeignKey(Users, on_delete=models.CASCADE)
    marked = models.BooleanField()
    datetime = models.DateTimeField()

    def __str__(self):
        return f"{self.student.name} - {self.lesson} {str(self.datetime)}"

