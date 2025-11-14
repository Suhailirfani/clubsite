from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import MembershipApplication, Member


@admin.register(MembershipApplication)
class MembershipApplicationAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'phone', 'submitted_at', 'payment_status', 'is_verified_by_admin', 'is_approved')
    list_filter = ('payment_status', 'is_verified_by_admin', 'is_approved')
    search_fields = ('full_name', 'email', 'phone')




@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ('member_id', 'user', 'joined_at')
    search_fields = ('member_id', 'user__username', 'user__email')