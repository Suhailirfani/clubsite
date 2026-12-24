from django.contrib import admin
from django.shortcuts import redirect
from django.urls import reverse
from .models import MembershipApplication, Member, TPLPlayer, HeroContent


@admin.register(MembershipApplication)
class MembershipApplicationAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'date_of_birth', 'phone', 'submitted_at', 'participate_in_tpl', 'payment_status', 'is_verified_by_admin', 'is_approved')
    list_filter = ('payment_status', 'is_verified_by_admin', 'is_approved', 'participate_in_tpl')
    search_fields = ('full_name', 'phone')


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ('member_id', 'user', 'joined_at')
    search_fields = ('member_id', 'user__username', 'user__email')


@admin.register(TPLPlayer)
class TPLPlayerAdmin(admin.ModelAdmin):
    list_display = ('player_code', 'name', 'area', 'position', 'dob', 'membership_number', 'registered_at')
    list_filter = ('area', 'position')
    search_fields = ('player_code', 'name', 'membership_number')
    actions = ['bulk_download_player_cards']

    @admin.action(description="Bulk Download Selected Player Cards (ZIP Studio)")
    def bulk_download_player_cards(self, request, queryset):
        ids = ",".join(str(pk) for pk in queryset.values_list("pk", flat=True))
        url = f"{reverse('tpl_admin_cards')}?ids={ids}"
        return redirect(url)


@admin.register(HeroContent)
class HeroContentAdmin(admin.ModelAdmin):
    list_display = ('title_label', 'is_active', 'headline_line_1', 'headline_line_2', 'headline_accent_word', 'updated_at')
    list_filter = ('is_active',)
    search_fields = ('title_label', 'headline_line_1', 'headline_line_2', 'description')