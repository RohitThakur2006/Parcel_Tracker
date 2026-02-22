from django.contrib import admin
from .models import User, Package, Checkpoint
# Register your models here.
admin.site.register(User)
admin.site.register(Package)
admin.site.register(Checkpoint)
