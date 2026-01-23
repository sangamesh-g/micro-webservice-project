from django.db import models
from uuid import uuid4


class BlacklistedToken(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    jti = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
