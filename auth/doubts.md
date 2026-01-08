CommandError: You must set settings.ALLOWED_HOSTS if DEBUG is False.
=>os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings.production"
)(also in production.py,debug=False)
"config.settings.production" → Django uses production settings
Controls DEBUG, ALLOWED_HOSTS, database, security, etc.

