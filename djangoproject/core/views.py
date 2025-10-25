from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.utils import OperationalError
from .models import Faculty, Department, Course, Student, Registration
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.urls import reverse

def index(request):
    """
    Public home page: handle missing DB gracefully.
    """
    db_error = False
    try:
        announcements = [
            {'title': 'ประกาศเรื่องการลงทะเบียน', 'date': '2025-10-01', 'body': 'กำหนดการลงทะเบียนเปิดวันที่ 1 พ.ย.'},
            {'title': 'วันหยุดประจำปี', 'date': '2025-11-20', 'body': 'มหาวิทยาลัยหยุดทำการในวันที่ 25 พ.ย.'},
        ]
        news = [
            {'title': 'โครงการฝึกงานนักศึกษา', 'date': '2025-09-15', 'summary': 'เปิดรับสมัครโครงการฝึกงาน 50 ที่นั่ง'},
            {'title': 'สัมมนาวิชาการ', 'date': '2025-10-05', 'summary': 'เชิญชวนส่งผลงานวิจัย'},
        ]
        events = [
            {'title': 'ปฐมนิเทศนักศึกษาใหม่', 'date': '2025-08-20'},
            {'title': 'สอบกลางภาค', 'date': '2025-10-30'},
        ]

        faculties = list(Faculty.objects.all()[:6])
        departments = list(Department.objects.select_related('faculty').all()[:8])
        courses = list(Course.objects.select_related('department').all()[:8])
    except OperationalError:
        db_error = True
        announcements = news = events = []
        faculties = departments = courses = []

    context = {
        'announcements': announcements,
        'news': news,
        'events': events,
        'faculties_sample': faculties,
        'departments_sample': departments,
        'courses_sample': courses,
        'db_error': db_error,
    }
    return render(request, 'index.html', context)


def faculty_list(request):
    db_error = False
    try:
        faculties = list(Faculty.objects.all())
    except OperationalError:
        db_error = True
        faculties = []
    return render(request, 'faculties.html', {'faculties': faculties, 'db_error': db_error})


def department_list(request):
    db_error = False
    try:
        departments = list(Department.objects.select_related('faculty').all())
    except OperationalError:
        db_error = True
        departments = []
    return render(request, 'departments.html', {'departments': departments, 'db_error': db_error})


def course_list(request):
    db_error = False
    try:
        courses = list(Course.objects.select_related('department').all())
    except OperationalError:
        db_error = True
        courses = []
    return render(request, 'courses.html', {'courses': courses, 'db_error': db_error})


# require login for student list (private)
@login_required
def student_list(request):
    db_error = False
    try:
        students = list(Student.objects.select_related('department').all())
    except OperationalError:
        db_error = True
        students = []
    return render(request, 'students.html', {'students': students, 'db_error': db_error})


# require login for registration (only logged-in students/staff can register)
@login_required
def registration_create(request):
    db_error = False
    try:
        if request.method == 'POST':
            student_id = request.POST.get('student')
            course_id = request.POST.get('course')
            year = int(request.POST.get('year') or 0)
            semester = request.POST.get('semester') or ''
            grade = request.POST.get('grade') or ''
            student = Student.objects.get(pk=student_id)
            course = Course.objects.get(pk=course_id)
            reg, created = Registration.objects.get_or_create(
                student=student, course=course, year=year, semester=semester,
                defaults={'units': course.units, 'grade': grade}
            )
            if not created:
                reg.grade = grade
                reg.units = course.units
                reg.save()
            return redirect('core:registrations')
        students = list(Student.objects.all())
        courses = list(Course.objects.all())
    except OperationalError:
        db_error = True
        students = []
        courses = []
    return render(request, 'registration_form.html', {'students': students, 'courses': courses, 'db_error': db_error})


# require login for viewing registrations
@login_required
def registration_list(request):
    db_error = False
    try:
        regs = list(Registration.objects.select_related('student', 'course').order_by('-created_at'))
    except OperationalError:
        db_error = True
        regs = []
    return render(request, 'registrations.html', {'registrations': regs, 'db_error': db_error})


# require login for results/grades
@login_required
def results_view(request):
    db_error = False
    results = []
    try:
        for s in Student.objects.all():
            regs = s.registrations.exclude(grade='').all()
            total_units = sum([r.units for r in regs]) if regs else 0
            if total_units:
                total_points = 0.0
                for r in regs:
                    gp = {'A':4.0,'B':3.0,'C':2.0,'D':1.0,'F':0.0}.get(r.grade,0.0)
                    total_points += gp * r.units
                gpa = total_points / total_units
            else:
                gpa = None
            results.append({'student': s, 'total_units': total_units, 'gpa': round(gpa,2) if gpa is not None else None})
    except OperationalError:
        db_error = True
        results = []
    return render(request, 'results.html', {'results': results, 'db_error': db_error})

# Signup view for new students (simple: creates Django user and Student entry)
def signup_view(request):
    """
    Simple signup for students: collects username, password, first_name, last_name, student_id, department(optional).
    """
    from django.contrib import messages
    from .models import Student, Department

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        password2 = request.POST.get('password2', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        student_id = request.POST.get('student_id', '').strip()
        dept_id = request.POST.get('department') or None

        if not username or not password:
            return render(request, 'registration.html', {'error': 'กรุณากรอก username และ password', 'departments': Department.objects.all()})

        if password != password2:
            return render(request, 'registration.html', {'error': 'รหัสผ่านไม่ตรงกัน', 'departments': Department.objects.all()})

        if User.objects.filter(username=username).exists():
            return render(request, 'registration.html', {'error': 'ชื่อผู้ใช้นี้มีอยู่แล้ว', 'departments': Department.objects.all()})

        user = User.objects.create_user(username=username, password=password, first_name=first_name, last_name=last_name)
        # create Student record only if student_id provided
        dept = Department.objects.filter(pk=dept_id).first() if dept_id else None
        if student_id:
            Student.objects.create(student_id=student_id, first_name=first_name, last_name=last_name, department=dept)
        # auto-login the user after signup
        login(request, user)
        return redirect('core:index')

    departments = Department.objects.all()
    return render(request, 'registration.html', {'departments': departments})
