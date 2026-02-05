#Django only discovers management commands inside installed apps. 
# Your apps/users package is an installed app, so its commands load.
#  Your common package likely isn’t in INSTALLED_APPS, so Django doesn’t search it for commands.


INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions', 
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'drf_spectacular',
    'corsheaders',
    'apps.users',
]


#
# [auth]
#     changepassword
#     createsuperuser

# [contenttypes]
#     remove_stale_contenttypes

# [django]
#     check
#     compilemessages
#     createcachetable
#     dbshell
#     diffsettings
#     dumpdata
#     flush
#     inspectdb
#     loaddata
#     makemessages
#     makemigrations
#     migrate
#     optimizemigration
#     sendtestemail
#     shell
#     showmigrations
#     sqlflush
#     sqlmigrate
#     sqlsequencereset
#     squashmigrations
#     startapp
#     startproject
#     test
#     testserver

# [drf_spectacular]
#     spectacular

# [rest_framework]
#     generateschema

# [sessions]
#     clearsessions

# [staticfiles]
#     collectstatic
#     findstatic
#     runserver

# [users]
#     EXCEPTIONS_TESTS
#     cleanup_expired_sessions
#     test_jwt_auth
#     test_sessions
