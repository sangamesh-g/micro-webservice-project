## A management command lets you run backend logic inside Django’s fully initialized environment, without HTTP, safely and repeatably.
when you run 
<pre>python manage.py test_jwt_auth</pre>
<hr>
Django executes this sequence:
<pre>
1. manage.py starts
2. DJANGO_SETTINGS_MODULE is loaded
3. django.setup() is called
4. INSTALLED_APPS are loaded
5. App registry initialized
6. Models are ready
7. Auth backend ready
8. SimpleJWT settings loaded
9. Your command is discovered
10. Command.handle() is executed
</pre>

<hr>

1️⃣ What is a Django management command (core idea)
<pre>
A management command is:

A Python class that Django can run from the terminal using manage.py

Example:

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver


All of these are management commands.

You are just creating your own command like these.
</pre>
2️⃣ Why management commands exist (why not scripts?)
<pre>
You could write:

python test.py


But management commands give you:

Feature	Why it matters
Django settings loaded	DB, models, cache, logging ready
App discovery	Works across apps
Environment safety	Uses same config as server
Reusable	CI, cron, admin scripts
Standard interface	--options, help, verbosity

👉 Production teams never use raw scripts for Django logic
</pre>
3️⃣ How Django finds management commands (important mental model)
<pre>
Django scans INSTALLED_APPS and looks for this path:

<app_name>/
 └── management/
     └── commands/
         └── <command_name>.py


If Django finds this → command is registered.

⚠️ Folder names are NOT optional.
</pre>
4️⃣ Minimal required structure (must remember)
<pre>
Let’s say your app is users.

Folder structure
users/
 ├── __init__.py
 ├── apps.py
 ├── models.py
 ├── management/
 │   ├── __init__.py
 │   └── commands/
 │       ├── __init__.py
 │       └── test.py


❗ Every folder must contain __init__.py
Otherwise Python won’t treat it as a module.
</pre>
5️⃣ Minimal test.py command (initial setup)
# users/management/commands/test.py
<pre>
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = "Test command for users app"

    def handle(self, *args, **options):
        self.stdout.write("Hello from test command")


Run it:

python manage.py test


Output:

Hello from test command


That’s it. That’s the foundation.
</pre>

6️⃣ What each part does (line by line)
<pre>
from django.core.management.base import BaseCommand


Base class for all commands.

class Command(BaseCommand):

Django expects this exact class name.
If you rename it → command won’t load.
help = "Test command for users app"


This shows when you run:

python manage.py help

def handle(self, *args, **options):

This is the entry point.
Everything starts here.
self.stdout.write("Hello")


Why not print()?

Because:
supports verbosity
integrates with Django output system
works in CI/CD

7️⃣ Adding arguments (real-world usage)
<pre>
Example: command with arguments
class Command(BaseCommand):
    help = "Create dummy users"

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=10)

    def handle(self, *args, **options):
        count = options["count"]
        self.stdout.write(f"Creating {count} users")


Run:

python manage.py test --count 50
</pre>

8️⃣ Using Django models inside command
<pre>
You can safely use ORM:

from users.models import User

def handle(self, *args, **options):
    User.objects.create(username="test")


Because:
✔ settings loaded
✔ DB configured
✔ migrations applied
</pre>
9️⃣ Command lifecycle (important)
<pre>
When you run:

python manage.py test


Django does:

1. Load settings.py
2. Initialize apps
3. Setup logging
4. Discover commands
5. Execute handle()


So:
logging works
DB works
cache works
</pre>
🔟 Where SHOULD commands live? (architecture decision)
<pre>
This is the part most people get wrong.

Option 1️⃣ App-level commands (RECOMMENDED)
users/
 └── management/commands/
     ├── create_users.py
     ├── deactivate_users.py

When to use

Logic tightly coupled to app

Uses app models

Business logic

✔ Best for clean architecture
✔ Easy ownership
✔ Easy testing

👉 This is the default recommendation
</pre>
<pre>
Option 2️⃣ Common / shared commands
common/
 └── management/commands/
     ├── cleanup_logs.py
     ├── reindex_search.py

When to use:
Cross-cutting tasks
Infra / ops commands
Maintenance jobs
Examples:
cleanup old sessions
rotate API keys
verify data consistency
</pre>
<pre>
Option 3️⃣ Project-level commands (⚠️ not recommended)

Putting commands directly under project root app (auth_service/).
Why this is discouraged:
Blurs responsibility
Harder to scale
Breaks modularity
Use only if:
very small project
temporary scripts
</pre>
<pre>
1️⃣1️⃣ Naming best practices
Good	Bad
sync_users.py	test.py
cleanup_tokens.py	do_stuff.py
backfill_profiles.py	temp.py

Command name becomes CLI API — treat it seriously.
</pre>
<pre>
1️⃣2️⃣ Logging inside management commands (important for you)

Since you already set up logging:

import logging
logger = logging.getLogger("users.commands")

def handle(self, *args, **options):
    logger.info("Command started")


Logs go to:
console
files
JSON
(as per your logging config)
</pre>
<pre>
1️⃣3️⃣ When to use management commands vs Celery vs cron
Use case	Tool
One-time task	Management command
Manual admin action	Management command
Scheduled periodic job	Cron → command
Long async task	Celery
User-triggered	View / API

Commands are the foundation even for cron jobs.
</pre><hr>
<pre>
1️⃣4️⃣ Common mistakes (avoid these)

❌ Missing __init__.py
❌ Naming class something other than Command
❌ Business logic inside command instead of service
❌ Hardcoding environment values
❌ Using print() instead of stdout.write

</pre>

1️⃣5️⃣ Ideal real-world pattern (clean architecture)
<pre>
# users/services/user_cleanup.py
def cleanup_inactive_users():
    ...

# users/management/commands/cleanup_users.py
from users.services.user_cleanup import cleanup_inactive_users

class Command(BaseCommand):
    def handle(self, *args, **options):
        cleanup_inactive_users()


✔ Commands = orchestration
✔ Services = logic

This scales beautifully.
</pre>
<hr>

<pre>

✅ Final summary (pin this)
Management Command =
CLI entry point into Django runtime


Discovered via management/commands

Lives inside apps
Uses ORM safely
Used for admin, infra, maintenance
NOT a dumping ground for logic

</pre>