from django.db import models

class Faculty(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.name

class Department(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, blank=True)
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='departments')

    def __str__(self):
        return self.name

class Course(models.Model):
    code = models.CharField(max_length=50)
    name = models.CharField(max_length=200)
    units = models.PositiveIntegerField(default=3)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='courses')

    def __str__(self):
        return f"{self.code} - {self.name}"

class Student(models.Model):
    student_id = models.CharField(max_length=50, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.student_id} - {self.first_name} {self.last_name}"

class Registration(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='registrations')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    year = models.PositiveIntegerField()
    semester = models.CharField(max_length=20)
    units = models.PositiveIntegerField()
    grade = models.CharField(max_length=2, blank=True)

    class Meta:
        unique_together = ('student', 'course', 'year', 'semester')

    def __str__(self):
        return f"{self.student} - {self.course}"
