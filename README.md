# Digital Learning Course Platform

A Django REST Framework-based backend application for managing online courses, lessons, learner enrollment, progress tracking, and certificate generation.

## Features

### User Roles

- **Learner:** Browse published courses, enroll, complete lessons, track progress, and retrieve certificates.
- **Instructor:** Create courses, add lessons, and publish their own courses.
- **Admin:** Manage platform resources and access administrative functionality.

### Course Management

- Create courses with title and description.
- Support three course statuses: Draft, Published, and Archived.
- Display only published courses to learners.
- Search courses by title and description.
- Paginated course listing.

### Lesson Management

- Add lessons to courses.
- Maintain lesson sequence using sequence numbers.
- Support required and optional lessons.
- Prevent duplicate lesson sequence numbers within a course.

### Enrollment

- Learners can enroll in published courses.
- Prevent duplicate enrollments.
- Restrict enrollment in draft and archived courses.

### Progress Tracking

- Complete lessons in the required sequence.
- Calculate progress automatically on the server.
- Calculate progress using required lessons only.
- Handle courses without required lessons.

### Certificate Generation

- Automatically generate a certificate after all required lessons are completed.
- Generate a unique UUID certificate reference.
- Store certificate issue timestamps.
- Prevent duplicate certificates for an enrollment.
- Restrict certificate access to the enrolled learner.

### Security and Validation

- Role-based access control.
- Instructor ownership validation.
- Learner-specific enrollment and progress access.
- Input validation through Django REST Framework serializers.
- Database constraints for data integrity.

## Technology Stack

- Python
- Django
- Django REST Framework
- SQLite
- Django ORM

## Project Structure

```text
learning_platform/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── ...
│
├── courses/
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── permissions.py
│   ├── views.py
│   ├── urls.py
│   ├── tests.py
│   └── ...
│
├── manage.py
├── requirements.txt
└── README.md
```

## Project Setup

### 1. Clone the repository

```bash
git clone https://github.com/JOELTSAJU/digital-learning-course-platform.git
cd digital-learning-course-platform
```

Replace `YOUR_REPOSITORY_URL` with your GitHub repository URL.

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows PowerShell**

```powershell
.\venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply database migrations

```bash
python manage.py migrate
```

The migration files are included in the repository.

### 5. Create an administrator

```bash
python manage.py createsuperuser
```

### 6. Run the development server

```bash
python manage.py runserver
```

The application runs at:

`http://127.0.0.1:8000/`

Django Admin:

`http://127.0.0.1:8000/admin/`

**Configuration note:** The included settings are intended for local development and assessment. Before production deployment, configure a secure secret key, disable debug mode, and use environment-based configuration.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/courses/` | List published courses |
| GET | `/api/courses/{id}/` | Retrieve course details |
| POST | `/api/instructor/courses/` | Create a draft course |
| POST | `/api/instructor/courses/{id}/lessons/` | Add a lesson |
| POST | `/api/instructor/courses/{id}/publish/` | Publish a course |
| POST | `/api/courses/{id}/enroll/` | Enroll in a course |
| POST | `/api/lessons/{id}/complete/` | Complete a lesson |
| GET | `/api/courses/{id}/progress/` | Retrieve course progress |
| GET | `/api/courses/{id}/certificate/` | Retrieve certificate |

### Search and Pagination

Course search supports the `search` query parameter.

Example:

```http
GET /api/courses/?search=Python
```

Course listing uses page-number pagination with a page size of 10.

Example:

```http
GET /api/courses/?page=2
```

## Authentication

The application uses Django REST Framework authentication and role-based permissions.

API browser login:

`http://127.0.0.1:8000/api-auth/login/`

Access to protected endpoints depends on the authenticated user's role and resource ownership.

## Running Tests

Run the automated test suite:

```bash
python manage.py test courses
```

The test suite currently contains **24 passing tests** covering:

- Learner enrollment.
- Duplicate enrollment prevention.
- Draft and archived course restrictions.
- Lesson sequence validation.
- Required and optional lesson progress.
- Zero-required-lesson progress.
- Certificate generation and uniqueness.
- Certificate access restrictions.
- Instructor course creation and ownership.
- Role-based access restrictions.
- Learner data isolation.
- Authentication requirements.
- Invalid resource IDs and payload validation.
- Course search and pagination.

## Database Design

The application uses the following models:

- **UserProfile:** Stores user roles.
- **Course:** Stores course information and publication status.
- **Lesson:** Stores course lessons and their sequence.
- **Enrollment:** Tracks learner enrollment.
- **LessonProgress:** Records completed lessons.
- **Certificate:** Stores issued certificates and unique references.

Database constraints enforce:

- Unique lesson sequence numbers within a course.
- Unique learner-course enrollments.
- Unique lesson completion records per enrollment.
- One certificate per enrollment.

## Known Limitations and Future Improvements

- SQLite is used for the assessment and local development.
- Production deployment should use a production-grade database such as PostgreSQL.
- Database transactions and uniqueness constraints protect important operations against duplicate records. Stronger transaction locking and concurrency testing should be considered for simultaneous lesson-completion requests in production.
- Additional production hardening would include rate limiting, logging, deployment configuration, and secure environment-based secrets.

## License

Created as a backend development assessment project.
