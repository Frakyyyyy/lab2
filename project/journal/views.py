from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.shortcuts import redirect, render

from .decorators import teacher_required
from .forms import AttendanceForm, RegisterForm, PeriodForm
from .models import Attendance, Group, Student


def home(request):
    return render(request, 'home.html')



def about(request):
    return render(request, 'about.html')


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('home')
    return redirect('home')

@login_required
def my_attendance(request):
    if not request.user.is_student():
        return redirect('home')
    records = request.user.student_profile.attendance_set.order_by('-date')
    return render(request, 'my_attendance.html', {'records': records})

def absentees(request):
    students = (
        Student.objects
        .annotate(
            absences=Count(
                'attendance',
                filter=Q(attendance__present=False),
            ),
        )
        .filter(absences__gt=5)
        .order_by('-absences', 'name')
    )
    return render(request, 'absentees.html', {'students': students})

@teacher_required
def teacher_panel(request):
    return render(request, 'teacher_panel.html')

@teacher_required
def attendance_stats(request):
    form = PeriodForm(request.GET or None)
    start = end = None

    if form.is_valid() and form.cleaned_data.get('start'):
        start = form.cleaned_data['start']
        end = form.cleaned_data['end']

    date_q = Q()
    if start and end:
        date_q = Q(attendance__date__range=(start, end))

    students = (
        Student.objects.select_related('group')
        .annotate(
            total=Count('attendance', filter=date_q),
            attended=Count(
                'attendance',
                filter=date_q & Q(attendance__present=True),
            ),
            absences=Count(
                'attendance',
                filter=date_q & Q(attendance__present=False),
            ),
        )
        .order_by('-absences', 'name', 'pk')
    )

    rows = []
    for s in students:
        percent = round(s.attended * 100 / s.total, 1) if s.total else None
        rows.append({
            'student': s,
            'total': s.total,
            'attended': s.attended,
            'absences': s.absences,
            'percent': percent,
        })

    return render(request, 'stats.html', {'rows': rows, 'form': form})

@login_required
def profile(request):
    if request.user.is_teacher():
        return redirect('home')

    student = (
        request.user.student_profile
        if request.user.is_student()
        else None
    )
    return render(request, 'profile.html', {'student': student})


@teacher_required
def attendance_stats(request):
    students = (
        Student.objects
        .annotate(
            total=Count('attendance'),
            attended=Count(
                'attendance',
                filter=Q(attendance__present=True),
            ),
            absences=Count(
                'attendance',
                filter=Q(attendance__present=False),
            ),
        )
        .order_by('name')
    )

    rows = []
    for s in students:
        if s.total > 0:
            percent = round(s.attended / s.total * 100, 1)
        else:
            percent = 0
        rows.append({
            'student': s,
            'total': s.total,
            'attended': s.attended,
            'absences': s.absences,
            'percent': percent,
        })

    return render(request, 'stats.html', {'rows': rows})


@teacher_required
def group_stats(request):
    groups = (
        Group.objects
        .annotate(
            student_count=Count('student', distinct=True),
            present_count=Count(
                'student__attendance',
                filter=Q(student__attendance__present=True),
            ),
        )
        .order_by('name', 'pk')
    )
    return render(request, 'group_stats.html', {'groups': groups})

@teacher_required
def add_attendance(request):
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('attendance_add')
    else:
        form = AttendanceForm()
    return render(request, 'add_attendance.html', {'form': form})