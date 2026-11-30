
from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient

from .models import (
    UserProfile,
    Course,
    Lesson,
    Enrollment,
    LessonProgress,
    Certificate
)


class CoursePlatformTests(TestCase):

    def setUp(self):
        self.client = APIClient()

        # Create learner
        self.learner = User.objects.create_user(
            username="testlearner",
            password="test123"
        )
        UserProfile.objects.create(
            user=self.learner,
            role="Learner"
        )

        # Create instructor
        self.instructor = User.objects.create_user(
            username="testinstructor",
            password="test123"
        )
        UserProfile.objects.create(
            user=self.instructor,
            role="Instructor"
        )

        # Create published course
        self.course = Course.objects.create(
            title="Python Testing",
            description="Learn Python",
            instructor=self.instructor,
            status="Published"
        )

        # Create two required lessons
        self.lesson1 = Lesson.objects.create(
            course=self.course,
            title="Introduction",
            content="Python basics",
            sequence_number=1,
            required=True
        )

        self.lesson2 = Lesson.objects.create(
            course=self.course,
            title="Variables",
            content="Python variables",
            sequence_number=2,
            required=True
        )

        self.client.force_authenticate(user=self.learner)

    def test_learner_can_enroll(self):
        response = self.client.post(
            f"/api/courses/{self.course.id}/enroll/"
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Enrollment.objects.count(), 1)

    def test_duplicate_enrollment_prevented(self):
        url = f"/api/courses/{self.course.id}/enroll/"

        self.client.post(url)
        response = self.client.post(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Enrollment.objects.count(), 1)

    def test_cannot_complete_lesson_out_of_order(self):
        Enrollment.objects.create(
            learner=self.learner,
            course=self.course
        )

        response = self.client.post(
            f"/api/lessons/{self.lesson2.id}/complete/"
        )

        self.assertEqual(response.status_code, 400)

    def test_progress_calculation(self):
        enrollment = Enrollment.objects.create(
            learner=self.learner,
            course=self.course
        )

        LessonProgress.objects.create(
            enrollment=enrollment,
            lesson=self.lesson1
        )

        response = self.client.get(
            f"/api/courses/{self.course.id}/progress/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["progress_percentage"], 50.0
        )

    def test_certificate_generated_once(self):
        Enrollment.objects.create(
            learner=self.learner,
            course=self.course
        )

        self.client.post(
            f"/api/lessons/{self.lesson1.id}/complete/"
        )

        response = self.client.post(
            f"/api/lessons/{self.lesson2.id}/complete/"
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Certificate.objects.count(), 1)

        # Try completing the final lesson again
        self.client.post(
            f"/api/lessons/{self.lesson2.id}/complete/"
        )

        self.assertEqual(Certificate.objects.count(), 1)

    def test_cannot_enroll_in_draft_course(self):
        self.course.status = "Draft"
        self.course.save()

        response = self.client.post(
            f"/api/courses/{self.course.id}/enroll/"
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(Enrollment.objects.count(), 0)

    def test_cannot_enroll_in_archived_course(self):
        self.course.status = "Archived"
        self.course.save()

        response = self.client.post(
            f"/api/courses/{self.course.id}/enroll/"
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(Enrollment.objects.count(), 0)

    def test_optional_lesson_does_not_count_towards_progress(self):
        Enrollment.objects.create(
            learner=self.learner,
            course=self.course
        )

        optional_lesson = Lesson.objects.create(
            course=self.course,
            title="Optional Topic",
            content="Extra content",
            sequence_number=3,
            required=False
        )

        # Complete both required lessons first
        self.client.post(
            f"/api/lessons/{self.lesson1.id}/complete/"
        )

        self.client.post(
            f"/api/lessons/{self.lesson2.id}/complete/"
        )

        # Now complete the optional lesson
        response = self.client.post(
            f"/api/lessons/{optional_lesson.id}/complete/"
        )

        self.assertEqual(response.status_code, 201)

        progress_response = self.client.get(
            f"/api/courses/{self.course.id}/progress/"
        )

        self.assertEqual(
            progress_response.data["progress_percentage"],
            100.0
        )

    def test_progress_with_zero_required_lessons(self):
        course = Course.objects.create(
            title="Optional Only Course",
            description="No mandatory lessons",
            instructor=self.instructor,
            status="Published"
        )

        Lesson.objects.create(
            course=course,
            title="Optional Lesson",
            content="Extra material",
            sequence_number=1,
            required=False
        )

        Enrollment.objects.create(
            learner=self.learner,
            course=course
        )

        response = self.client.get(
            f"/api/courses/{course.id}/progress/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["progress_percentage"],
            0
        )

    def test_certificate_unavailable_before_completion(self):
        Enrollment.objects.create(
            learner=self.learner,
            course=self.course
        )

        response = self.client.get(
            f"/api/courses/{self.course.id}/certificate/"
        )

        self.assertEqual(response.status_code, 404)
    
    def test_course_search(self):
        Course.objects.create(
            title="React Development",
            description="Learn frontend development",
            instructor=self.instructor,
            status="Published"
        )

        response = self.client.get(
            "/api/courses/?search=React"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["title"],
            "React Development"
        )

    def test_course_pagination(self):
        for i in range(11):
            Course.objects.create(
                title=f"Extra Course {i}",
                description="Pagination testing",
                instructor=self.instructor,
                status="Published"
            )

        response = self.client.get("/api/courses/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 12)
        self.assertEqual(len(response.data["results"]), 10)
        self.assertIsNotNone(response.data["next"])



class AuthorizationTests(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.learner = User.objects.create_user(
            username="learner_test",
            password="test123"
        )
        UserProfile.objects.create(
            user=self.learner,
            role="Learner"
        )

        self.instructor = User.objects.create_user(
            username="instructor_test",
            password="test123"
        )
        UserProfile.objects.create(
            user=self.instructor,
            role="Instructor"
        )
        self.other_instructor = User.objects.create_user(
             username="other_instructor",
             password="test123"
        )
        UserProfile.objects.create(
            user=self.other_instructor,
             role="Instructor"
        )                
        

        self.other_learner = User.objects.create_user(
            username="other_learner",
            password="test123"
        )
        UserProfile.objects.create(
            user=self.other_learner,
            role="Learner"
        )

        self.course = Course.objects.create(
            title="Django Basics",
            description="Learn Django",
            instructor=self.instructor,
            status="Published"
        )

    def test_instructor_can_create_course(self):
        self.client.force_authenticate(user=self.instructor)

        response = self.client.post(
            "/api/instructor/courses/",
            {
                "title": "Advanced Python",
                "description": "Advanced Python concepts"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.data["instructor"],
            self.instructor.id
        )

    def test_learner_cannot_create_course(self):
        self.client.force_authenticate(user=self.learner)

        response = self.client.post(
            "/api/instructor/courses/",
            {
                "title": "Unauthorized Course",
                "description": "Should not be created"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 403)

    def test_learner_cannot_view_another_learners_progress(self):
        Enrollment.objects.create(
            learner=self.other_learner,
            course=self.course
        )

        self.client.force_authenticate(user=self.learner)

        response = self.client.get(
            f"/api/courses/{self.course.id}/progress/"
        )

        self.assertEqual(response.status_code, 404)

    def test_unauthenticated_user_cannot_enroll(self):
        self.client.force_authenticate(user=None)

        response = self.client.post(
            f"/api/courses/{self.course.id}/enroll/"
        )

        self.assertIn(response.status_code, [401, 403])

    def test_instructor_cannot_add_lesson_to_another_instructors_course(self):
        self.client.force_authenticate(user=self.other_instructor)

        response = self.client.post(
            f"/api/instructor/courses/{self.course.id}/lessons/",
            {
                "title": "Unauthorized Lesson",
                "content": "Should not be added",
                "sequence_number": 1,
                "required": True
            },
            format="json"
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Lesson.objects.count(), 0)

    def test_instructor_cannot_publish_another_instructors_course(self):
        self.client.force_authenticate(user=self.other_instructor)

        response = self.client.post(
            f"/api/instructor/courses/{self.course.id}/publish/"
        )

        self.assertEqual(response.status_code, 403)

        self.course.refresh_from_db()
        self.assertEqual(self.course.status, "Published")

    def test_learner_cannot_access_another_learners_certificate(self):
        other_enrollment = Enrollment.objects.create(
            learner=self.other_learner,
            course=self.course
        )

        Certificate.objects.create(
            enrollment=other_enrollment
        )

        self.client.force_authenticate(user=self.learner)

        response = self.client.get(
            f"/api/courses/{self.course.id}/certificate/"
        )

        self.assertEqual(response.status_code, 404)

    def test_invalid_course_id_returns_404(self):
        self.client.force_authenticate(user=self.learner)

        response = self.client.get(
            "/api/courses/99999/"
        )

        self.assertEqual(response.status_code, 404)

    def test_empty_course_title_is_rejected(self):
        self.client.force_authenticate(user=self.instructor)

        response = self.client.post(
            "/api/instructor/courses/",
            {
                "title": "",
                "description": "A course without a title"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 400)

    def test_duplicate_lesson_sequence_is_rejected(self):
        self.client.force_authenticate(user=self.instructor)

        Lesson.objects.create(
            course=self.course,
            title="First Lesson",
            content="First lesson content",
            sequence_number=1,
            required=True
        )

        response = self.client.post(
            f"/api/instructor/courses/{self.course.id}/lessons/",
            {
                "title": "Duplicate Lesson",
                "content": "Duplicate sequence",
                "sequence_number": 1,
                "required": True
            },
            format="json"
        )

        self.assertEqual(response.status_code, 400)

    def test_invalid_lesson_id_returns_404(self):
        self.client.force_authenticate(user=self.learner)

        response = self.client.post(
            "/api/lessons/99999/complete/"
        )

        self.assertEqual(response.status_code, 404)

    def test_missing_course_description_is_rejected(self):
        self.client.force_authenticate(user=self.instructor)

        response = self.client.post(
            "/api/instructor/courses/",
            {
                "title": "Incomplete Course"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 400)
