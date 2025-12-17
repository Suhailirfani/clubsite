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


]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)