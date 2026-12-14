# WorkBridge

## Project Description

WorkBridge is a web-based project handover management system designed to ensure that important project information is properly documented and transferred when team roles and responsibilities change.

The system allows project members and authorized personnel to manage handover records, monitor progress, and maintain organized project information.

## Core Feature: Handover Record Management

Handover Record Management is the main feature of WorkBridge.

It allows authorized users to create, view, update, and delete handover records containing important project information.

The feature includes:

- Handover record creation
- Handover record viewing
- Handover record editing
- Handover record deletion
- Assignment of handover responsibilities
- Handover progress tracking
- Active assigned handovers
- Completed handover history
- Handover record searching
- Role-based access restrictions

## Standard Features

- Account Registration
- Login and Logout
- Role-Based User Dashboard
- User Profile Management

## User Roles

| Role | Access |
|---|---|
| Administrator | Manage and review all handover records |
| Project Manager | Manage and review all handover records |
| Project Member | Create and manage their own records and update assigned handover progress |

## Technologies Used

- Python
- Django
- PostgreSQL
- HTML
- CSS
- Git
- GitHub

## Project Structure

```text
WorkBridge/
├── accounts/
│   ├── migrations/
│   ├── templates/
│   │   └── accounts/
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── handovers/
│   ├── migrations/
│   ├── templates/
│   │   └── handovers/
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── workbridge/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── static/
│   └── images/
│
├── docs/
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/LoucilleMarieTupaz/WorkBridge-Tupaz-LoucilleMarie-G05
```

```bash
cd WorkBridge
```

### 2. Create a Virtual Environment

```bash
py -m venv .venv
```

### 3. Activate the Virtual Environment

Windows:

```bash
.venv\Scripts\activate
```

### 4. Install Dependencies

```bash
py -m pip install -r requirements.txt
```

### 5. Configure Environment Variables

Copy `.env.example` and rename the copy to `.env`.

Update the values using your PostgreSQL database credentials.

### 6. Apply Database Migrations

```bash
py manage.py migrate
```

### 7. Create an Administrator Account

```bash
py manage.py createsuperuser
```

### 8. Run the Development Server

```bash
py manage.py runserver
```

Open:

http://127.0.0.1:8000/

## Running Tests

Run the complete test suite:

```bash
py manage.py test
```

Run handover tests:

```bash
py manage.py test handovers
```

Run account tests:

```bash
py manage.py test accounts
```

Check Django configuration:

```bash
py manage.py check
```

## Database

WorkBridge uses PostgreSQL for data persistence.

Database connection settings are configured through environment variables.

## GitHub Workflow

The project uses the following branching structure:

- `main`: Stable application code.
- `develop`: Integration branch.
- `feature/*`: Individual feature development branches.

Feature branches are merged into `develop` through Pull Requests. The completed development branch is then merged into `main`.

## Documentation

The PD2 Completion Report is located inside the `docs/` folder.