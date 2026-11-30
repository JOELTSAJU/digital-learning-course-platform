
from rest_framework import serializers
from .models import Course, Lesson


class LessonSerializer(serializers.ModelSerializer):

    class Meta:
        model = Lesson
        fields = [
            'id',
            'title',
            'content',
            'sequence_number',
            'required'
        ]

    def validate_sequence_number(self, value):
        course = self.context.get('course')

        if course and Lesson.objects.filter(
            course=course,
            sequence_number=value
        ).exists():
            raise serializers.ValidationError(
                "A lesson with this sequence number already exists."
            )

        return value


class CourseSerializer(serializers.ModelSerializer):

    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = [
            'id',
            'title',
            'description',
            'instructor',
            'status',
            'created_at',
            'lessons'
        ]

        read_only_fields = [
            'instructor',
            'created_at',
            'status'
        ]

    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError(
                "Course title cannot be empty."
            )

        return value.strip()
