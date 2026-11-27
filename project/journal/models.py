from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.db import models


class User(AbstractUser):
    def is_student(self):
        return hasattr(self, 'student_profile')

    def is_teacher(self):
        return hasattr(self, 'teacher_profile')
    
    def __str__(self):
        return self.username

class Group(models.Model):
    name = models.CharField('Название группы', max_length=100)

    class Meta:
        verbose_name = 'Группа'
        verbose_name_plural = 'Группы'

    def __str__(self):
        return self.name


class Student(models.Model):
    name = models.CharField('ФИО студента', max_length=100)
    group = models.ForeignKey(
        Group, on_delete=models.CASCADE, related_name='student',
        verbose_name='Группа',
    )
    user_profile = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='student_profile',
        verbose_name='Учётная запись',
    )

    class Meta:
        verbose_name = 'Студент'
        verbose_name_plural = 'Студенты'

    def __str__(self):
        return self.name


class Teacher(models.Model):
    name = models.CharField('ФИО преподавателя', max_length=100)
    user_profile = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='teacher_profile',
        verbose_name='Учётная запись',
    )

    class Meta:
        verbose_name = 'Преподаватель'
        verbose_name_plural = 'Преподаватели'

    def __str__(self):
        return self.name


class Attendance(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='attendance',
        verbose_name='Студент',
    )
    date = models.DateField('Дата')
    present = models.BooleanField('Присутствовал', default=False)

    class Meta:
        verbose_name = 'Посещаемость'
        verbose_name_plural = 'Посещаемость'
        unique_together = ('student', 'date')

    def __str__(self):
        return f'{self.student.name} — {self.date}'