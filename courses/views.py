
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.pagination import PageNumberPagination

from .models import (
    Course,
    Lesson,
    Enrollment,
    LessonProgress,
    Certificate
)

from .serializers import CourseSerializer, LessonSerializer

from .permissions import (
    IsInstructorOrAdmin,
    IsLearner,
    is_admin
)


class CourseListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        courses = Course.objects.filter(status='Published')

        search = request.query_params.get('search')

        if search:
            courses = courses.filter(
                Q(title__icontains=search) |
                Q(description__icontains=search)
            )

        paginator = PageNumberPagination()
        paginator.page_size = 10

        page = paginator.paginate_queryset(courses, request)
        serializer = CourseSerializer(page, many=True)

        return paginator.get_paginated_response(serializer.data)


class CourseDetailView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, pk):
        course = get_object_or_404(
            Course,
            pk=pk,
            status='Published'
        )

        serializer = CourseSerializer(course)
        return Response(serializer.data)


class InstructorCourseCreateView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsInstructorOrAdmin
    ]

    def post(self, request):
        serializer = CourseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        course = serializer.save(
            instructor=request.user,
            status='Draft'
        )

        return Response(
            CourseSerializer(course).data,
            status=status.HTTP_201_CREATED
        )


class AddLessonView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsInstructorOrAdmin
    ]

    def post(self, request, pk):
        course = get_object_or_404(Course, pk=pk)

        if not (
            is_admin(request.user)
            or course.instructor_id == request.user.id
        ):
            return Response(
                {"error": "You cannot manage this course"},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = LessonSerializer(
    data=request.data,
    context={'course': course}
)
        serializer.is_valid(raise_exception=True)

        lesson = serializer.save(course=course)

        return Response(
            LessonSerializer(lesson).data,
            status=status.HTTP_201_CREATED
        )


class PublishCourseView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsInstructorOrAdmin
    ]

    def post(self, request, pk):
        course = get_object_or_404(Course, pk=pk)

        if not (
            is_admin(request.user)
            or course.instructor_id == request.user.id
        ):
            return Response(
                {"error": "You cannot manage this course"},
                status=status.HTTP_403_FORBIDDEN
            )

        course.status = 'Published'
        course.save(update_fields=['status'])

        return Response({
            "message": "Course published successfully"
        })




class EnrollmentView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsLearner
    ]

    def post(self, request, pk):

        course = get_object_or_404(
            Course,
            pk=pk,
            status='Published'
        )

        enrollment, created = Enrollment.objects.get_or_create(
            learner=request.user,
            course=course
        )

        if not created:
            return Response(
                {"message": "You are already enrolled"},
                status=status.HTTP_200_OK
            )

        return Response(
            {
                "message": "Successfully enrolled",
                "course": course.title,
                "enrolled_at": enrollment.enrolled_at
            },
            status=status.HTTP_201_CREATED
        )





class LessonCompletionView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsLearner
    ]

    def post(self, request, pk):

        lesson = get_object_or_404(Lesson, pk=pk)

        enrollment = get_object_or_404(
            Enrollment,
            learner=request.user,
            course=lesson.course
        )

        # Find earlier required lessons
        previous_lessons = Lesson.objects.filter(
            course=lesson.course,
            required=True,
            sequence_number__lt=lesson.sequence_number
        )

        # Check which earlier lessons are completed
        completed_lessons = LessonProgress.objects.filter(
            enrollment=enrollment,
            lesson__in=previous_lessons
        ).values_list('lesson_id', flat=True)

        # Block completion if an earlier required lesson is pending
        if previous_lessons.exclude(
            id__in=completed_lessons
        ).exists():

            return Response(
                {"error": "Complete earlier required lessons first"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Record completion
               # Record completion and check certificate eligibility
        with transaction.atomic():

            progress, created = LessonProgress.objects.get_or_create(
                enrollment=enrollment,
                lesson=lesson
            )

            required_lessons = Lesson.objects.filter(
                course=lesson.course,
                required=True
            )

            total_required = required_lessons.count()

            completed_required = LessonProgress.objects.filter(
                enrollment=enrollment,
                lesson__in=required_lessons
            ).count()

            certificate = None

            if (
                total_required > 0
                and completed_required == total_required
            ):
                certificate, certificate_created = (
                    Certificate.objects.get_or_create(
                        enrollment=enrollment
                    )
                )

        if not created:
            return Response(
                {"message": "Lesson already completed"},
                status=status.HTTP_200_OK
            )

        response_data = {
            "message": "Lesson completed successfully",
            "lesson": lesson.title,
            "completed_at": progress.completed_at
        }

        if certificate:
            response_data["certificate"] = {
                "reference": str(certificate.reference),
                "issued_at": certificate.issued_at
            }

        return Response(
            response_data,
            status=status.HTTP_201_CREATED
        )

class CourseProgressView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsLearner
    ]

    def get(self, request, pk):

        enrollment = get_object_or_404(
            Enrollment,
            learner=request.user,
            course_id=pk
        )

        required_lessons = Lesson.objects.filter(
            course=enrollment.course,
            required=True
        )

        total_lessons = required_lessons.count()

        completed_lessons = LessonProgress.objects.filter(
            enrollment=enrollment,
            lesson__in=required_lessons
        ).count()

        if total_lessons == 0:
            percentage = 0
        else:
            percentage = round(
                (completed_lessons / total_lessons) * 100,
                2
            )

        return Response({
            "course": enrollment.course.title,
            "total_required_lessons": total_lessons,
            "completed_required_lessons": completed_lessons,
            "progress_percentage": percentage
        })


class CertificateView(APIView):
    permission_classes = [IsAuthenticated, IsLearner]

    def get(self, request, pk):
        enrollment = get_object_or_404(
            Enrollment,
            learner=request.user,
            course_id=pk
        )

        certificate = get_object_or_404(
            Certificate,
            enrollment=enrollment
        )

        return Response({
            "course": enrollment.course.title,
            "certificate_reference": str(certificate.reference),
            "issued_at": certificate.issued_at
        })