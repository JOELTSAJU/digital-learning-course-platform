# Digital Learning Course Platform

A Django REST Framework-based backend application for managing online courses, lessons, learner enrollment, progress tracking, and certificate generation.

## 1. Project Overview

The Digital Learning Course Platform provides a backend system for online learning. It supports three user roles: Learner, Instructor, and Admin.

Learners can browse published courses, enroll, complete lessons, track their learning progress, and retrieve certificates. Instructors can create courses, add lessons, and publish their own courses. Administrators have platform management access.

## 2. Features

### User Roles

- **Learner:** Browse courses, enroll, complete lessons, track progress, and retrieve certificates.
- **Instructor:** Create courses, add lessons, and publish their own courses.
- **Admin:** Manage platform resources and access administrative functionality.

### Course Management

- Create courses with a title and description.
- Support Draft, Published, and Archived statuses.
- Display only published courses in public course listings.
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

## 3. Technology Stack

- Python
- Django
- Django REST Framework
- SQLite
- Django ORM

## 4. Project Structure

```text
learning_platform/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── courses/
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── permissions.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
│
├── manage.py
├── requirements.txt
└── README.md
```

## 5. Installation and Setup

### Prerequisites

- Python 3.10 or later
- pip
- Git

### Step 1: Clone the repository

```bash
git clone https://github.com/JOELTSAJU/digital-learning-course-platform.git
cd digital-learning-course-platform
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate the environment.

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Configure a secure Django secret key and debug setting through environment variables if your settings are configured to read them.

Do not commit secret keys or `.env` files to the repository.

### Step 5: Apply database migrations

```bash
python manage.py migrate
```

Migration files are included in the repository.

### Step 6: Create an administrator

```bash
python manage.py createsuperuser
```

### Step 7: Run the development server

```bash
python manage.py runserver
```

Application URL:

`http://127.0.0.1:8000/`

Django Admin:

`http://127.0.0.1:8000/admin/`

## 6. API Contract

All API endpoints use the `/api/` prefix.

Protected endpoints require authentication and appropriate role permissions.

### Course APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/courses/` | List published courses |
| GET | `/api/courses/{id}/` | Retrieve published course details |
| POST | `/api/instructor/courses/` | Create a draft course |
| POST | `/api/instructor/courses/{id}/publish/` | Publish an owned course |

**Create a course**

```http
POST /api/instructor/courses/
Content-Type: application/json
```

Request:

```json
{
    "title": "Python Programming",
    "description": "Learn Python from the basics"
}
```

A successful request returns `201 Created`. The course is created with Draft status.

### Lesson APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/instructor/courses/{id}/lessons/` | Add a lesson |
| POST | `/api/lessons/{id}/complete/` | Complete a lesson |

**Add a lesson**

```http
POST /api/instructor/courses/1/lessons/
Content-Type: application/json
```

Request:

```json
{
    "title": "Introduction to Python",
    "content": "Learn Python fundamentals",
    "sequence_number": 1,
    "required": true
}
```

A successful request returns `201 Created`.

### Enrollment API

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/courses/{id}/enroll/` | Enroll in a published course |

Example:

```http
POST /api/courses/1/enroll/
```

Successful response:

```json
{
    "message": "Successfully enrolled",
    "course": "Python Programming",
    "enrolled_at": "2026-12-01T10:00:00Z"
}
```

- `201 Created`: Enrollment successful.
- `200 OK`: Already enrolled.
- `404 Not Found`: Course does not exist or is not published.

### Progress API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/courses/{id}/progress/` | Retrieve learner progress |

Example:

```http
GET /api/courses/1/progress/
```

Example response:

```json
{
    "course": "Python Programming",
    "total_required_lessons": 5,
    "completed_required_lessons": 3,
    "progress_percentage": 60.0
}
```

Progress is calculated using required lessons only.

### Certificate API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/courses/{id}/certificate/` | Retrieve the learner's certificate |

Example:

```http
GET /api/courses/1/certificate/
```

Example response:

```json
{
    "course": "Python Programming",
    "certificate_reference": "generated-uuid-reference",
    "issued_at": "2026-12-01T10:00:00Z"
}
```

A certificate is available only after all required lessons are completed.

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

The paginated response includes:

- `count`: Total matching courses.
- `next`: Next page URL.
- `previous`: Previous page URL.
- `results`: Courses on the current page.

### Common HTTP Status Codes

| Status | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource successfully created |
| 400 | Invalid request or business-rule violation |
| 401 | Authentication required |
| 403 | Permission denied |
| 404 | Resource not found |

## 7. Authentication and Permissions

The application uses Django REST Framework authentication and custom role-based permissions.

API browser login:

`http://127.0.0.1:8000/api-auth/login/`

Access is controlled according to the user's role and resource ownership.

- Learners can access their own enrollments, progress, and certificates.
- Instructors can manage their own courses.
- Administrators have elevated management access.

## 8. Architecture and Design

The application follows Django's Model-View-Serializer architecture using Django REST Framework.

### Models

The database consists of six main models:

- **UserProfile:** Stores the role associated with a user.
- **Course:** Stores course information, instructor, status, and creation timestamp.
- **Lesson:** Stores lesson content, sequence number, and required/optional status.
- **Enrollment:** Connects learners to courses.
- **LessonProgress:** Records completed lessons for each enrollment.
- **Certificate:** Stores certificate references and issue timestamps.

### Serializers

Serializers validate incoming API data and convert model instances into JSON responses.

They also enforce input validation, including course title and lesson sequence validation.

### Views

API views implement the application business logic, including:

- Course listing and retrieval.
- Course creation and publishing.
- Lesson creation and completion.
- Learner enrollment.
- Progress calculation.
- Certificate generation and retrieval.

### Permissions

Custom permission classes enforce role-based access and instructor ownership.

### Database Design and Integrity

The application uses relational models and Django ORM.

Database constraints enforce:

- Unique lesson sequence numbers within a course.
- Unique learner-course enrollments.
- Unique lesson completion records per enrollment.
- One certificate per enrollment.

Transactions and `get_or_create()` are used in important operations to help prevent duplicate records.

## 9. Running Automated Tests

Run the test suite using:

```bash
python manage.py test courses
```

The project currently contains **24 passing automated tests**.

Test coverage includes:

- Learner enrollment.
- Duplicate enrollment prevention.
- Draft and archived course restrictions.
- Lesson completion sequence validation.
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

Additional project checks:

```bash
python manage.py check
```

```bash
python manage.py makemigrations --check --dry-run
```

## 10. Known Limitations and Production Hardening

### Known Limitations

- SQLite is used for local development and assessment purposes.
- Stronger transaction locking and concurrency testing are needed for simultaneous lesson-completion requests.
- The current application provides backend APIs rather than a complete frontend learning interface.

### Production Hardening Considerations

- Use PostgreSQL or another production-grade relational database.
- Store secret keys and environment-specific settings securely.
- Disable Django debug mode in production.
- Configure allowed hosts and HTTPS.
- Add API rate limiting and request monitoring.
- Implement logging and error monitoring.
- Strengthen transaction locking for concurrent lesson-completion operations.
- Expand automated tests to cover concurrent requests and production deployment scenarios.

## 11. License

Created as a backend development assessment project.
