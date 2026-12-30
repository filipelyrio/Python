from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Episode, Movie, User

fields = list(UserAdmin.fieldsets)
fields.append(("History", {"fields": ("watched",)}))
UserAdmin.fieldsets = tuple(fields)

# Register your models here.
admin.site.register(Movie)
admin.site.register(Episode)
admin.site.register(User, UserAdmin)
