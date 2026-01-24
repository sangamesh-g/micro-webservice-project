from django.db import models
'''
Problem blacklist doesn’t solve
If attacker steals refresh token before logout:
->they can refresh forever
'''
'''
| Field        | Reason                             |
| ------------ | ---------------------------------- |
| `jti`        | unique token identifier (JWT spec) |
| `is_active`  | rotation invalidation              |
| `user_id`    | auditing / bulk revoke             |
| `created_at` | debugging / cleanup                |
'''
class RefreshTokenRecord(models.Model):
    jti = models.CharField(max_length=255, unique=True)
    user_id = models.UUIDField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
