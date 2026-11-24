from django.http import HttpResponseBadRequest, HttpRequest
from django.utils import timezone
from django.shortcuts import render, redirect
from attendance.models import Users, Attendance
from django.views.decorators.http import require_http_methods

@require_http_methods(['GET'])
def view_student(request: HttpRequest):
    selected_group = request.GET.get('group')
    selected_date = request.GET.get('date')
    selected_lesson = request.GET.get('lesson')
    all_groups = Users.objects.values_list('group', flat=True).distinct()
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