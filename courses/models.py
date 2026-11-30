
from django.db import models
from django.contrib.auth.models import User
import uuid

class UserProfile(models.Model):

    ROLE_CHOICES = [
        ('Learner', 'Learner'),
        ('Instructor', 'Instructor'),
        ('Admin', 'Admin'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='Learner'
    )

    def __str__(self):
        return f"{self.user.username} - {self.role}"












class Course(models.Model):

    STATUS_CHOICES = [
        ('Draft', 'Draft'),
        ('Published', 'Published'),
        ('Archived', 'Archived'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    instructor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='courses'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Draft'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Lesson(models.Model):

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='lessons'
    )
    title = models.CharField(max_length=200)
    content = models.TextField()
    sequence_number = models.PositiveIntegerField()
    required = models.BooleanField(default=True)

    class Meta:
        ordering = ['sequence_number']
        constraints = [
            models.UniqueConstraint(
                fields=['course', 'sequence_number'],
                name='unique_lesson_sequence_per_course'
            )
        ]

    def __str__(self):
        return self.title


class Enrollment(models.Model):

    learner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='enrollments'
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='enrollments'
    )

    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['learner', 'course'],
                name='unique_learner_course_enrollment'
            )
        ]

    def __str__(self):
        return f"{self.learner.username} - {self.course.title}"

class LessonProgress(models.Model):

    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.CASCADE,
        related_name='lesson_progress'
    )

    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name='progress_records'
    )

    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['enrollment', 'lesson'],
                name='unique_lesson_progress'
            )
        ]

class Certificate(models.Model):

    enrollment = models.OneToOneField(
        Enrollment,
        on_delete=models.CASCADE,
        related_name='certificate'
    )

    reference = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    issued_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return str(self.reference)