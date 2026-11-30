from django.contrib import admin

# Register your models here.
from .models import UserProfile, Course, Lesson, Enrollment, LessonProgress, Certificate

admin.site.register(UserProfile)
admin.site.register(Course)
admin.site.register(Lesson)
admin.site.register(Enrollment)
admin.site.register(LessonProgress)
admin.site.register(Certificate)