import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    telegram_chat_id=models.CharField(max_length=50, blank=True, null=True)
    telegram_link_token=models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    
    def __str__(self):
        return self.username

class Package(models.Model):
    user=models.ForeignKey(User, on_delete=models.CASCADE, related_name='packages')
    tracking_number=models.CharField(max_length=50)
    custom_name=models.CharField(max_length=255, blank=True, null=True)
    courier_name=models.CharField(max_length=100, blank=True, null=True)
    is_active=models.BooleanField(default=True)
    error_retry_count=models.IntegerField(default=0)
    last_checked_at=models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.custom_name or self.tracking_number} ({self.user.username})"
    

class Checkpoint(models.Model):
    package = models.ForeignKey(Package, on_delete=models.CASCADE, related_name='checkpoints')
    scan_time = models.DateTimeField()
    location = models.CharField(max_length=255, blank=True, null=True)
    message = models.CharField(max_length=255)
    status_type = models.CharField(max_length=50, blank=True, null=True) 
    expected_delivery = models.CharField(max_length=100, blank=True, null=True)
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['package', 'scan_time', 'message'], 
                name='unique_checkpoint_update'
            )
        ]

    def __str__(self):
        return f"{self.package.custom_name} - {self.scan_time.strftime('%Y-%m-%d %H:%M')} - {self.message}"