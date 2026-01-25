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