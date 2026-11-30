from django.urls import path

from .views import (
    CourseListView,
    CourseDetailView,
    InstructorCourseCreateView,
    AddLessonView,
    PublishCourseView,
     EnrollmentView,
    LessonCompletionView,
    CourseProgressView,
    CertificateView,


)

urlpatterns = [
    path('courses/', CourseListView.as_view()),
    path('courses/<int:pk>/', CourseDetailView.as_view()),

    path(
        'instructor/courses/',
        InstructorCourseCreateView.as_view()
    ),

    path(
        'instructor/courses/<int:pk>/lessons/',
        AddLessonView.as_view()
    ),

    path(
        'instructor/courses/<int:pk>/publish/',
        PublishCourseView.as_view()
    ),
    path(
    'courses/<int:pk>/enroll/',
    EnrollmentView.as_view()
),
path(
    'lessons/<int:pk>/complete/',
    LessonCompletionView.as_view()
),

path(
    'courses/<int:pk>/progress/',
    CourseProgressView.as_view()
),

path(
    'courses/<int:pk>/certificate/',
     CertificateView.as_view()
),
]