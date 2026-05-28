# Django Management Commands Guide

## 📋 Overview

A management command lets you run backend logic inside Django's fully initialized environment, without HTTP, safely and repeatably.

---

## 🔄 Command Execution Sequence

When you run:

```bash
python manage.py test_jwt_auth
```

Django executes this sequence:

1. `manage.py` starts
2. `DJANGO_SETTINGS_MODULE` is loaded
3. `django.setup()` is called
4. `INSTALLED_APPS` are loaded
5. App registry initialized
6. Models are ready
7. Auth backend ready
8. SimpleJWT settings loaded
9. Your command is discovered
10. `Command.handle()` is executed

---

## 🎯 What is a Django Management Command?

A management command is a Python class that Django can run from the terminal using `manage.py`.

### Built-in Examples:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

All of these are management commands. You can create your own custom commands just like these.

---

## 💡 Why Management Commands? (vs. Regular Scripts)

You could write:

```bash
python test.py
```

But management commands give you:

| Feature                | Why it Matters                   |
| ---------------------- | -------------------------------- |
| Django settings loaded | DB, models, cache, logging ready |
| App discovery          | Works across apps                |
| Environment safety     | Uses same config as server       |
| Reusable               | CI, cron, admin scripts          |
| Standard interface     | --options, help, verbosity       |

**👉 Production teams never use raw scripts for Django logic**

---

## 📁 How Django Finds Commands

Django scans `INSTALLED_APPS` and looks for this path:

```
<app_name>/
 └── management/
     └── commands/
         └── <command_name>.py
```

If Django finds this → command is registered.

**⚠️ Folder names are NOT optional.**

---

## 🏗️ Required Structure

Let's say your app is `users`.

### Folder Structure

```
users/
 ├── __init__.py
 ├── apps.py
 ├── models.py
 ├── management/
 │   ├── __init__.py
 │   └── commands/
 │       ├── __init__.py
 │       └── test.py
```

**❗ Every folder must contain `__init__.py`**  
Otherwise Python won't treat it as a module.

---

## 🚀 Minimal Command Example

### File: `users/management/commands/test.py`

```python
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = "Test command for users app"

    def handle(self, *args, **options):
        self.stdout.write("Hello from test command")
```

### Run it:

```bash
python manage.py test
```

**Output:**

```
Hello from test command
```

---

## 🔧 Advanced Command Features

### Adding Arguments

```python
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = 'Process user data'

    def add_arguments(self, parser):
        parser.add_argument('user_id', type=int, help='User ID to process')
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force processing',
        )

    def handle(self, *args, **options):
        user_id = options['user_id']
        force = options['force']

        self.stdout.write(f'Processing user {user_id}')
        if force:
            self.stdout.write('Forcing operation')
```

### Usage:

```bash
python manage.py process_user 123 --force
```

---

## 🎨 Output Styling

### Success Messages

```python
self.stdout.write(self.style.SUCCESS('✅ Operation completed'))
```

### Warning Messages

```python
self.stdout.write(self.style.WARNING('⚠️ Warning: Check logs'))
```

### Error Messages

```python
self.stdout.write(self.style.ERROR('❌ Operation failed'))
```

### Custom Colors

```python
self.stdout.write(self.style.HTTP_INFO('ℹ️ Information'))
self.stdout.write(self.style.NOTICE('📢 Notice'))
```

---

## 📝 Complete Example: Cleanup Command

### File: `users/management/commands/cleanup_expired_sessions.py`

```python
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.users.models import UserSession

class Command(BaseCommand):
    help = 'Clean up expired user sessions'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be deleted without deleting',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']

        # Get expired sessions
        expired_sessions = UserSession.objects.filter(
            is_active=True,
            expires_at__lt=timezone.now()
        )

        count = expired_sessions.count()

        if dry_run:
            self.stdout.write(
                self.style.WARNING(f'Would delete {count} sessions')
            )
            return

        # Delete expired sessions
        expired_sessions.update(is_active=False)

        self.stdout.write(
            self.style.SUCCESS(f'✅ Cleaned up {count} expired sessions')
        )
```

### Usage:

```bash
# Dry run (preview)
python manage.py cleanup_expired_sessions --dry-run

# Actual cleanup
python manage.py cleanup_expired_sessions
```

---

## 🔍 Common Use Cases

### 1. Database Migrations

```bash
python manage.py migrate
```

### 2. Create Test Data

```bash
python manage.py create_test_users --count=100
```

### 3. Scheduled Tasks (Cron)

```bash
# In crontab
0 2 * * * /path/to/venv/bin/python /path/to/manage.py cleanup_sessions
```

### 4. CI/CD Pipeline

```bash
python manage.py test
python manage.py check --deploy
python manage.py collectstatic --noinput
```

---

## ⚠️ Best Practices

### ✅ Do:

- Add helpful `help` text
- Use `self.stdout.write()` for output
- Add `--dry-run` for destructive operations
- Handle errors gracefully
- Add progress indicators for long operations

### ❌ Don't:

- Use `print()` (use `self.stdout.write()` instead)
- Hardcode values (use arguments)
- Skip error handling
- Make irreversible changes without confirmation

---

## 🧪 Testing Commands

```python
from io import StringIO
from django.core.management import call_command
from django.test import TestCase

class CommandTestCase(TestCase):
    def test_cleanup_command(self):
        out = StringIO()
        call_command('cleanup_expired_sessions', stdout=out)
        self.assertIn('Cleaned up', out.getvalue())
```

---

## 📚 Resources

- [Django Management Commands Documentation](https://docs.djangoproject.com/en/stable/howto/custom-management-commands/)
- [BaseCommand API Reference](https://docs.djangoproject.com/en/stable/ref/django-admin/)

---
