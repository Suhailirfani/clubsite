from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.views import LoginView, LogoutView

from .forms import MembershipApplicationForm, TPLPlayerRegistrationForm, HeroContentForm
from .models import MembershipApplication, Member, TPLPlayer, HeroContent

def landing(request):
    blood_groups = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]
    hero = HeroContent.objects.filter(is_active=True).first()
    context = {
        "hero": hero,
        "total_applications": MembershipApplication.objects.count(),
        "approved_members": MembershipApplication.objects.filter(is_approved=True).count(),
        "tpl_signups": TPLPlayer.objects.count(),
        "blood_donors_count": MembershipApplication.objects.exclude(blood__in=["", None]).count(),
        "blood_groups": blood_groups,
    }
    return render(request, 'clubhome/landing.html', context)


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
            if request.POST.get("blood") != "OTHER":
                request.POST._mutable = True
                request.POST["other_blood"] = ""
                request.POST._mutable = False
            form.save()
            return redirect("apply_success")
        else:
            messages.error(
                request,
                "This mobile number is already registered. "
                "Please use a different mobile number to register another family member."
            )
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
        "tpl_players_count": TPLPlayer.objects.count(),
        "hero_count": HeroContent.objects.count(),
        "active_hero": HeroContent.objects.filter(is_active=True).first(),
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
    return redirect("landing")

@login_required
def membership_card(request):
    return render(request, "clubhome/membership_card.html")

@staff_member_required
def admin_membership_card(request, pk):
    # pk is MembershipApplication ID or Member ID?
    member = Member.objects.get(pk=pk)
    return render(request, "clubhome/membership_card.html", {"member": member})

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from django.http import HttpResponse
from django.contrib.admin.views.decorators import staff_member_required
from .models import MembershipApplication


def generate_applications_pdf(queryset, title):
    # Create PDF response
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{title}.pdf"'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    # Title
    p.setFont("Helvetica-Bold", 16)
    p.drawString(2 * cm, height - 2 * cm, f"United Thazhapra – {title}")

    # Table headers
    p.setFont("Helvetica-Bold", 12)
    y = height - 3.5 * cm

    p.drawString(1.5 * cm, y, "SL")
    p.drawString(3 * cm, y, "Name")
    p.drawString(8.5 * cm, y, "Phone")
    p.drawString(12 * cm, y, "Status")

    p.setFont("Helvetica", 11)
    y -= 0.8 * cm
    sl = 1

    for app in queryset:
        if y < 2 * cm:  # New page
            p.showPage()
            y = height - 2 * cm
            p.setFont("Helvetica", 11)

        status = "Approved" if app.is_approved else "Pending"

        p.drawString(1.5 * cm, y, str(sl))
        p.drawString(3 * cm, y, app.full_name)
        p.drawString(8.5 * cm, y, app.phone)
        p.drawString(12 * cm, y, status)

        y -= 0.7 * cm
        sl += 1

    p.showPage()
    p.save()
    return response

@staff_member_required
def pdf_all_applications(request):
    apps = MembershipApplication.objects.all().order_by("submitted_at")
    return generate_applications_pdf(apps, "All_Applications")


@staff_member_required
def pdf_approved_applications(request):
    apps = MembershipApplication.objects.filter(is_approved=True).order_by("submitted_at")
    return generate_applications_pdf(apps, "Approved_Applications")


@staff_member_required
def pdf_pending_applications(request):
    apps = MembershipApplication.objects.filter(is_approved=False).order_by("submitted_at")
    return generate_applications_pdf(apps, "Pending_Applications")


from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.utils import get_column_letter
from .models import MembershipApplication
import os


def download_members_excel(request):
    wb = Workbook()
    ws = wb.active
    ws.title = "Club Members"

    # Headers
    headers = [
        "Full Name",
        "Date of Birth",
        "Phone",
        "Address",
        "Blood Group",
        "Education",
        "TPL Participation",
        "Photo"
    ]
    ws.append(headers)

    members = MembershipApplication.objects.all()

    row_num = 2  # because header is row 1

    for member in members:
        ws.row_dimensions[row_num].height = 80

        ws.append([
            member.full_name,
            member.date_of_birth,
            member.phone,
            member.address,
            member.blood if member.blood != "OTHER" else member.other_blood,
            member.education,
            "Yes" if member.participate_in_tpl else "No",
            ""  # placeholder for image
        ])

        # Insert Image
        if member.photo and os.path.exists(member.photo.path):
            img = XLImage(member.photo.path)
            img.height = 80
            img.width = 80

            img_col = get_column_letter(8)  # Photo column (H)
            ws.add_image(img, f"{img_col}{row_num}")

        row_num += 1

    # Adjust column width
    widths = [25, 15, 15, 30, 15, 20, 18, 15]
    for i, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width

    # Response
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="club_members.xlsx"'

    wb.save(response)
    return response


@login_required
def edit_application(request, pk):
    app = get_object_or_404(MembershipApplication, pk=pk)

    if request.method == "POST":
        form = MembershipApplicationForm(request.POST, request.FILES, instance=app)
        if form.is_valid():
            form.save()
            messages.success(request, "Application updated successfully.")
            return redirect("applications")
    else:
        form = MembershipApplicationForm(instance=app)

    return render(request, "clubhome/edit_application.html", {
        "form": form,
        "application": app
    })

@login_required
def delete_application(request, pk):
    app = get_object_or_404(MembershipApplication, pk=pk)
    app.delete()
    messages.success(request, "Application deleted successfully.")
    return redirect("applications")


@login_required
def bulk_delete_applications(request):
    if request.method == "POST":
        ids = request.POST.getlist("selected_ids")

        if ids:
            MembershipApplication.objects.filter(id__in=ids).delete()
            messages.success(request, f"{len(ids)} applications deleted successfully.")
        else:
            messages.warning(request, "No applications selected.")

    return redirect("applications")


def blood_donors_list(request):
    donors = MembershipApplication.objects.exclude(blood__in=["", None])

    selected_blood = request.GET.get("blood")
    if selected_blood:
        donors = donors.filter(blood=selected_blood)

    blood_groups = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]

    return render(request, "clubhome/blood_donors_list.html", {
        "donors": donors,
        "selected_blood": selected_blood,
        "blood_groups": blood_groups,
    })


# =========================================================
# THAZHAPRA PREMIER LEAGUE (TPL SEASON 8) — DEDICATED MODULE
# =========================================================
from django.db.models import Q
from django.urls import reverse


def _tpl_stats():
    qs = TPLPlayer.objects.all()
    return {
        "total": qs.count(),
        "gk": qs.filter(position="GK").count(),
        "attack": qs.filter(position__in=["CF", "RW", "LW"]).count(),
        "defense": qs.filter(position__in=["CB", "RB", "LB"]).count(),
    }


def tpl_hub(request):
    """Dedicated TPL Season 8 hub with auction poster, registration form & live preview."""
    initial = {}
    if request.user.is_authenticated:
        try:
            member = request.user.member
            initial["membership_number"] = member.member_id
            if member.application and member.application.full_name:
                initial["name"] = member.application.full_name
            if member.application and member.application.date_of_birth:
                initial["dob"] = member.application.date_of_birth
        except Exception:
            pass

    if request.method == "POST":
        form = TPLPlayerRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            player = form.save()
            # Allow the player who just registered in this session to view/download their own generated card
            my_ids = request.session.get("my_tpl_player_ids", [])
            if player.pk not in my_ids:
                my_ids.append(player.pk)
                request.session["my_tpl_player_ids"] = my_ids
            messages.success(
                request,
                f"Registration successful! {player.name} ({player.player_code}) is officially in the TPL Season 8 Auction Pool."
            )
            return redirect(f"{reverse('tpl_player_card', args=[player.pk])}?created=1")
    else:
        form = TPLPlayerRegistrationForm(initial=initial)

    recent_players = TPLPlayer.objects.all()[:6] if (request.user.is_authenticated and request.user.is_staff) else []
    context = {
        "form": form,
        "stats": _tpl_stats(),
        "recent_players": recent_players,
        "area_choices": TPLPlayer.AREA_CHOICES,
        "position_choices": TPLPlayer.POSITION_CHOICES,
    }
    return render(request, "clubhome/tpl_hub.html", context)


def tpl_player_card(request, pk):
    """Generated official TPL Season 8 Auction Player Card (Admin-only, or registrant's own session card)."""
    is_staff = request.user.is_authenticated and request.user.is_staff
    own_ids = request.session.get("my_tpl_player_ids", [])
    if not is_staff and pk not in own_ids:
        messages.error(request, "Only club admins can view registered player cards.")
        return redirect("login")

    player = get_object_or_404(TPLPlayer, pk=pk)
    just_created = request.GET.get("created") == "1"
    return render(request, "clubhome/tpl_player_card.html", {
        "player": player,
        "just_created": just_created,
    })


@staff_member_required(login_url="login")
def tpl_players_list(request):
    """Admin-only filterable & searchable TPL Season 8 registered players table."""
    players = TPLPlayer.objects.all()

    q = request.GET.get("q", "").strip()
    selected_area = request.GET.get("area", "").strip()
    selected_position = request.GET.get("position", "").strip()

    if q:
        players = players.filter(
            Q(name__icontains=q)
            | Q(membership_number__icontains=q)
            | Q(player_code__icontains=q)
        )
    if selected_area:
        players = players.filter(area=selected_area)
    if selected_position:
        players = players.filter(position=selected_position)

    return render(request, "clubhome/tpl_players_list.html", {
        "players": players,
        "stats": _tpl_stats(),
        "filtered_count": players.count(),
        "q": q,
        "selected_area": selected_area,
        "selected_position": selected_position,
        "area_choices": TPLPlayer.AREA_CHOICES,
        "position_choices": TPLPlayer.POSITION_CHOICES,
    })


@staff_member_required(login_url="login")
def tpl_admin_cards(request):
    """Admin Player Card Download Studio: single PNG, bulk ZIP, and print/PDF sheets."""
    players = TPLPlayer.objects.all()

    ids_param = request.GET.get("ids", "").strip()
    if ids_param:
        id_list = [int(i) for i in ids_param.split(",") if i.strip().isdigit()]
        if id_list:
            players = players.filter(pk__in=id_list)

    selected_area = request.GET.get("area", "").strip()
    selected_position = request.GET.get("position", "").strip()
    q = request.GET.get("q", "").strip()

    if q:
        players = players.filter(
            Q(name__icontains=q)
            | Q(membership_number__icontains=q)
            | Q(player_code__icontains=q)
        )
    if selected_area:
        players = players.filter(area=selected_area)
    if selected_position:
        players = players.filter(position=selected_position)

    return render(request, "clubhome/tpl_admin_cards.html", {
        "players": players,
        "stats": _tpl_stats(),
        "filtered_count": players.count(),
        "q": q,
        "selected_area": selected_area,
        "selected_position": selected_position,
        "ids_param": ids_param,
        "area_choices": TPLPlayer.AREA_CHOICES,
        "position_choices": TPLPlayer.POSITION_CHOICES,
    })


@staff_member_required(login_url="login")
def tpl_export_excel(request):
    """Export all registered TPL Season 8 players to Excel with embedded photos."""
    wb = Workbook()
    ws = wb.active
    ws.title = "TPL Season 8 Players"

    headers = [
        "Player Code",
        "പേര് (Name)",
        "ഏരിയ (Area)",
        "Position",
        "DOB",
        "Age",
        "Membership No.",
        "Registered At",
        "Photo",
    ]
    ws.append(headers)

    players = TPLPlayer.objects.all().order_by("id")
    row_num = 2

    for player in players:
        ws.row_dimensions[row_num].height = 75
        ws.append([
            player.player_code,
            player.name,
            player.get_area_display(),
            player.get_position_display(),
            player.dob.strftime("%d-%m-%Y") if player.dob else "",
            player.age if player.age is not None else "",
            player.membership_number,
            player.registered_at.strftime("%d-%m-%Y %H:%M") if player.registered_at else "",
            "",
        ])

        if player.photo and os.path.exists(player.photo.path):
            try:
                img = XLImage(player.photo.path)
                img.height = 70
                img.width = 70
                ws.add_image(img, f"{get_column_letter(9)}{row_num}")
            except Exception:
                pass

        row_num += 1

    widths = [14, 24, 26, 24, 14, 8, 18, 20, 14]
    for i, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="TPL_Season8_Players.xlsx"'
    wb.save(response)
    return response


@staff_member_required(login_url="login")
def tpl_delete_player(request, pk):
    """Allow staff admins to remove a duplicate or invalid TPL player entry."""
    player = get_object_or_404(TPLPlayer, pk=pk)
    if request.method == "POST":
        player_name = player.name
        player.delete()
        messages.success(request, f"Removed {player_name} from TPL Season 8 player list.")
    return redirect("tpl_players_list")


# =========================================================
# ADMIN CRUD — LANDING PAGE HERO COPY CONTENTS
# =========================================================
@staff_member_required(login_url="login")
def admin_hero_list(request):
    """List all Hero Copy presets with live status and quick actions."""
    hero_items = HeroContent.objects.all()
    active_hero = hero_items.filter(is_active=True).first()
    return render(request, "clubhome/admin_hero_list.html", {
        "hero_items": hero_items,
        "active_hero": active_hero,
    })


@staff_member_required(login_url="login")
def admin_hero_create(request):
    """Create a new Hero Copy preset."""
    if request.method == "POST":
        form = HeroContentForm(request.POST)
        if form.is_valid():
            hero = form.save()
            messages.success(request, f"Hero Copy '{hero.title_label}' created successfully.")
            return redirect("admin_hero_list")
    else:
        form = HeroContentForm()

    return render(request, "clubhome/admin_hero_form.html", {
        "form": form,
        "mode": "Create",
    })


@staff_member_required(login_url="login")
def admin_hero_edit(request, pk):
    """Update an existing Hero Copy preset."""
    hero = get_object_or_404(HeroContent, pk=pk)
    if request.method == "POST":
        form = HeroContentForm(request.POST, instance=hero)
        if form.is_valid():
            hero = form.save()
            messages.success(request, f"Hero Copy '{hero.title_label}' updated successfully.")
            return redirect("admin_hero_list")
    else:
        form = HeroContentForm(instance=hero)

    return render(request, "clubhome/admin_hero_form.html", {
        "form": form,
        "hero": hero,
        "mode": "Edit",
    })


@staff_member_required(login_url="login")
def admin_hero_activate(request, pk):
    """Set a Hero Copy preset as the active live hero on the landing page."""
    hero = get_object_or_404(HeroContent, pk=pk)
    if request.method == "POST":
        hero.is_active = True
        hero.save()
        messages.success(request, f"'{hero.title_label}' is now LIVE on the landing page.")
    return redirect("admin_hero_list")


@staff_member_required(login_url="login")
def admin_hero_delete(request, pk):
    """Delete a Hero Copy preset."""
    hero = get_object_or_404(HeroContent, pk=pk)
    if request.method == "POST":
        label = hero.title_label
        hero.delete()
        messages.success(request, f"Deleted Hero Copy '{label}'.")
    return redirect("admin_hero_list")
