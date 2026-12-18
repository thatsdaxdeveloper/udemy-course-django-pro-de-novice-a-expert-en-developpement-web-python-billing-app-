from django.contrib import admin

from apps.account.models import User


# Register your models here.
@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("username", "first_name", "last_name", "email", "is_active", "is_staff", "date_joined")
    search_fields = ("email", "first_name", "last_name")
