from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Attendance
from django.core.exceptions import ValidationError

class PeriodForm(forms.Form):
    start = forms.DateField(
        label='Начало',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )
    end = forms.DateField(
        label='Конец',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get('start')
        end = cleaned.get('end')
        if start and end and start > end:
            raise ValidationError('Начало периода позже конца.')
        return cleaned

class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email')


class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ('student', 'date', 'present')