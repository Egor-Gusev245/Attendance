from django.contrib.auth.hashers import make_password
from django.http import HttpResponseBadRequest, HttpRequest
from django.utils import timezone
from django.shortcuts import render, redirect
from attendance.models import Users, Attendance, Group
from django.views.decorators.http import require_http_methods
from attendance.choices import Role

@require_http_methods(['GET'])
def view_student(request: HttpRequest):
    selected_group = request.GET.get('group')
    selected_date = request.GET.get('date')
    selected_lesson = request.GET.get('lesson')
    all_groups = Group.objects.all()
    if selected_date and selected_lesson:
        present_student_ids = Attendance.objects.filter(
            lesson=selected_lesson,
            datetime__date=selected_date,
            marked=True,
        ).values_list('student_id', flat=True)
    else:
        present_student_ids = []
    if selected_group:
        students = Users.objects.filter(group=selected_group).order_by('name')
    else:
        students = Users.objects.none()
    context = {'students': students, 'selected_group': selected_group,
               'selected_date': selected_date, 'all_groups': all_groups, 'selected_lesson': selected_lesson, 'present_student_ids': present_student_ids}
    return render(request, 'attendance/attendance_list.html', context)

@require_http_methods(['POST'])
def view_attendance(request: HttpRequest):
    lesson = request.POST.get('lesson')
    present_ids = request.POST.getlist('present_students')
    present_date = request.POST.get('present_date')
    selected_group = request.POST.get('group')

    if not lesson or not present_date or not selected_group:
        return HttpResponseBadRequest('Ошибка: необходимо указать группу, предмет, дату')
    students = Users.objects.filter(group=selected_group).order_by('name')
    attendance_records = []
    for student in students:
        status = str(student.id) in present_ids
        attendance_records.append(Attendance(lesson=lesson,
                                             student_id=student.id,
                                             datetime=present_date,
                                             marked=status))
    Attendance.objects.bulk_create(attendance_records)
    return redirect(f'/attendance/?group={selected_group}')

@require_http_methods(['GET', 'POST'])
def register_view(request: HttpRequest):
    all_groups = Group.objects.all()
    roles = Role.choices
    context = {'all_groups': all_groups, 'roles': roles}
    if request.method == 'POST':
        name = request.POST.get('name')
        login = request.POST.get('login')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        role = request.POST.get('role')
        group_id = request.POST.get('group')

        if not name or not login or not password or not password_confirm or not role:
            return HttpResponseBadRequest('Ошибка! необходимо заполнить все поля')
        if password != password_confirm:
            context['error'] = 'Пароли не совпадают!'
            return render(request, 'attendance/register.html', context)
        if Users.objects.filter(login=login).exists():
            context['error'] = 'Логин уже занят!'
            return render(request, 'attendance/register.html', context)
        if role == Role.TEACHER:
            group_id = None
        elif role == Role.STUDENT and not group_id:
            return HttpResponseBadRequest('Студент обязан выбрать группу')
        Users.objects.create(name=name, login=login, password=make_password(password), role=role, group_id=group_id)
        return redirect(f'/attendance/')
    elif request.method == 'GET':
        return render(request, 'attendance/register.html', context)