from django.contrib.auth import views as auth_views
from django.urls import path
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path("login/", views.custom_login_view, name="login"),
    path("logout/", views.custom_logout_view, name="logout"),
    path('', views.landing, name='landing'),
    path('apply/', views.apply, name='apply'),
    path('apply-success/', views.apply_success, name='apply_success'),
    path('member-dashboard/', views.member_dashboard, name='member_dashboard'),
    path('admin-applications/', views.admin_applications_list, name='applications'),
    path('admin-app-details/<int:pk>/', views.admin_application_detail, name='admin_application_detail'),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("membership-card/", views.membership_card, name="membership_card"),
    path("membership-card/<int:pk>/", views.admin_membership_card, name="admin_membership_card"),  # admin
    path('member/profile/', views.profile_view, name='profile_view'),
    path("pdf/applications/", views.pdf_all_applications, name="pdf_all_applications"),
    path("pdf/applications/approved/", views.pdf_approved_applications, name="pdf_approved_applications"),
    path("pdf/applications/pending/", views.pdf_pending_applications, name="pdf_pending_applications"),
    # urls.py
    path("download-excel/", views.download_members_excel, name="download_members_excel"),
    path("application/edit/<int:pk>/", views.edit_application, name="edit_application"),
    path("application/delete/<int:pk>/", views.delete_application, name="delete_application"),
    path("applications/bulk-delete/", views.bulk_delete_applications, name="bulk_delete_applications"),
    path("blood-donors/", views.blood_donors_list, name="blood_donors_list"),

    # Thazhapra Premier League (TPL Season 8) Dedicated Section
    path("tpl/", views.tpl_hub, name="tpl_hub"),
    path("tpl/register/", views.tpl_hub, name="tpl_register"),
    path("tpl/players/", views.tpl_players_list, name="tpl_players_list"),
    path("tpl/player/<int:pk>/card/", views.tpl_player_card, name="tpl_player_card"),
    path("tpl/admin/cards/", views.tpl_admin_cards, name="tpl_admin_cards"),
    path("tpl/admin/excel/", views.tpl_export_excel, name="tpl_export_excel"),
    path("tpl/admin/delete/<int:pk>/", views.tpl_delete_player, name="tpl_delete_player"),

    # Admin CRUD for Landing Page Hero Copy Contents
    path("admin-hero/", views.admin_hero_list, name="admin_hero_list"),
    path("admin-hero/create/", views.admin_hero_create, name="admin_hero_create"),
    path("admin-hero/edit/<int:pk>/", views.admin_hero_edit, name="admin_hero_edit"),
    path("admin-hero/activate/<int:pk>/", views.admin_hero_activate, name="admin_hero_activate"),
    path("admin-hero/delete/<int:pk>/", views.admin_hero_delete, name="admin_hero_delete"),

]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)