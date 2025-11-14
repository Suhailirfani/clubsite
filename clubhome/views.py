from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.views import LoginView, LogoutView

from .forms import MembershipApplicationForm
from .models import MembershipApplication, Member

def landing(request):
    return render(request, 'clubhome/landing.html')


def home(request):
    return redirect("apply")


# -------------------------
# PUBLIC APPLICATION
# -------------------------
def apply(request):
    """Display public membership form."""
    if request.method == "POST":
        form = MembershipApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("apply_success")
    else:
        form = MembershipApplicationForm()

    return render(request, "clubhome/apply.html", {"form": form})


def apply_success(request):
    return render(request, "clubhome/apply_success.html")
    

# -------------------------
# ADMIN PERMISSIONS
# -------------------------
def is_admin(user):
    return user.is_staff


# -------------------------
# ADMIN: LIST ALL APPLICATIONS
# -------------------------
@user_passes_test(is_admin)
def admin_applications_list(request):
    apps = MembershipApplication.objects.order_by("-submitted_at")
    return render(request, "clubhome/admin_applications_list.html", {"applications": apps})


# -------------------------
# ADMIN: APPLICATION DETAIL + ACTIONS
# -------------------------
@user_passes_test(is_admin)
def admin_application_detail(request, pk):
    app = get_object_or_404(MembershipApplication, pk=pk)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "verify_payment":
            app.payment_status = True
            app.is_verified_by_admin = True
            app.save()
            messages.success(request, "Payment verified.")

        elif action == "approve":
            if not app.payment_status:
                messages.error(request, "Cannot approve until payment is verified.")
            else:
                app.is_approved = True
                app.save()
                messages.success(request, "Application approved. Member created automatically.")

        elif action == "reject":
            app.is_approved = False
            app.is_verified_by_admin = False
            app.payment_status = False
            app.remarks = request.POST.get("remarks", "")
            app.save()
            messages.warning(request, "Application rejected.")

        return redirect("admin_application_detail", pk=pk)

    return render(request, "clubhome/admin_application_detail.html", {"app": app})


# -------------------------
# MEMBER DASHBOARD
# -------------------------
@login_required
def member_dashboard(request):
    try:
        member = request.user.member
    except Member.DoesNotExist:
        messages.error(request, "You are not a verified member yet.")
        return redirect("apply")

    return render(request, "clubhome/member_dashboard.html", {"member": member})

@login_required
def profile_view(request):
    try:
        member = request.user.member
    except:
        messages.error(request, "You are not an approved member yet.")
        return redirect("apply")

    return render(request, "clubhome/profile.html", {"member": member})

from django.contrib.admin.views.decorators import staff_member_required
from .models import MembershipApplication, Member

@staff_member_required
def admin_dashboard(request):
    total_apps = MembershipApplication.objects.count()
    approved = MembershipApplication.objects.filter(is_approved=True).count()
    pending_payment = MembershipApplication.objects.filter(payment_status=False).count()
    pending_approval = MembershipApplication.objects.filter(payment_status=True, is_approved=False).count()

    recent_apps = MembershipApplication.objects.order_by('-submitted_at')[:5]

    context = {
        "total_apps": total_apps,
        "approved": approved,
        "pending_payment": pending_payment,
        "pending_approval": pending_approval,
        "recent_apps": recent_apps,
    }

    return render(request, "clubhome/admin_dashboard.html", context)

from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm

def custom_login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            # If admin
            if user.is_staff:
                return redirect("admin_dashboard")

            # If normal member
            return redirect("member_dashboard")

    else:
        form = AuthenticationForm()

    return render(request, "clubhome/login.html", {"form": form})

from django.contrib.auth import logout

def custom_logout_view(request):
    logout(request)
    return redirect("apply")

@login_required
def membership_card(request):
    return render(request, "clubhome/membership_card.html")

@staff_member_required
def admin_membership_card(request, pk):
    # pk is MembershipApplication ID or Member ID?
    member = Member.objects.get(pk=pk)
    return render(request, "clubhome/membership_card.html", {"member": member})
