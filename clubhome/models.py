from datetime import date
from io import BytesIO
from django.core.files.base import ContentFile
from django.db import models
from django.contrib.auth.models import User
from PIL import Image, ImageOps


class MembershipApplication(models.Model):
    BLOOD_GROUP_CHOICES = [
    ('A+', 'A+'),
    ('A-', 'A-'),
    ('B+', 'B+'),
    ('B-', 'B-'),
    ('O+', 'O+'),
    ('O-', 'O-'),
    ('AB+', 'AB+'),
    ('AB-', 'AB-'),
    ('OTHER', 'Other'),
    ]
    full_name = models.CharField(max_length=200)
    date_of_birth = models.DateField(null=True, blank=True, help_text="Date of Birth")
    phone = models.CharField(max_length=20, unique=True)
    address = models.TextField(blank=True)
    photo = models.ImageField(upload_to='member_photos/', null=True, blank=True)
    blood = models.CharField(
    max_length=20,
    choices=BLOOD_GROUP_CHOICES,
    null=True,
    blank=True
    )
    other_blood = models.CharField(
    max_length=50,
    null=True,
    blank=True
    )
    education = models.CharField(max_length=200, null=True, blank=True)
    participate_in_tpl = models.BooleanField(default=False, help_text="Interested in Thazhapra Football League?")

    submitted_at = models.DateTimeField(auto_now_add=True)


    payment_status = models.BooleanField(default=False) # True if payment verified
    is_verified_by_admin = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False)


    remarks = models.TextField(blank=True, null=True)


    def __str__(self):
        return f"{self.full_name} - {self.phone}"




class Member(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    application = models.OneToOneField(MembershipApplication, on_delete=models.CASCADE, related_name='member')
    member_id = models.CharField(max_length=30, unique=True)
    joined_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.member_id})"

class MemberSettings(models.Model):
    starting_id = models.IntegerField(default=1000)

    def __str__(self):
        return f"Membership Start ID: {self.starting_id}"


class TPLPlayer(models.Model):
    AREA_CHOICES = [
        ('MELE_MADRASSA', 'മേലെ മദ്രസ്സ (Mele Madrass)'),
        ('CHERIYA_PALLI', 'ചെറിയ പള്ളി'),
        ('AL_AMEEN_STREET', 'Al ആമീൻ സ്ട്രീറ്റ്'),
        ('PALLI_PARISARAM', 'പള്ളി പരിസരം'),
        ('THEKKEMUKKU', 'തെക്കേമുക്ക്'),
        ('KUNNUMPURAM', 'കുന്നുംപുറം'),
        ('POTHAMKULAM', 'പോതാംകുളം'),
        ('RATION_PEEDIKA_SIDE', 'റേഷൻ പീടിക side'),
    ]

    POSITION_CHOICES = [
        ('GK', 'ഗോൾ കീപ്പർ (Goalkeeper)'),
        ('CF', 'Center Forward'),
        ('RW', 'Right Wing'),
        ('LW', 'Left Wing'),
        ('CB', 'Center Back'),
        ('RB', 'Right Back'),
        ('LB', 'Left Back'),
    ]

    player_code = models.CharField(max_length=20, unique=True, blank=True)
    name = models.CharField(max_length=200, verbose_name="പേര് (Player Name)")
    area = models.CharField(max_length=40, choices=AREA_CHOICES, verbose_name="ഏരിയ (Area)")
    dob = models.DateField(verbose_name="Date of Birth (DOB)")
    membership_number = models.CharField(max_length=50, unique=True, verbose_name="Membership Number")
    photo = models.ImageField(upload_to='tpl_players/', verbose_name="Player Photo")
    position = models.CharField(max_length=10, choices=POSITION_CHOICES, verbose_name="Football Position")
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-registered_at']
        verbose_name = "TPL Player"
        verbose_name_plural = "TPL Players"

    @property
    def age(self):
        if not self.dob:
            return None
        today = date.today()
        years = today.year - self.dob.year - ((today.month, today.day) < (self.dob.month, self.dob.day))
        if years < 1 or years > 95:
            return None
        return years

    @property
    def position_group(self):
        if self.position == 'GK':
            return 'gk'
        if self.position in ('CF', 'RW', 'LW'):
            return 'attack'
        return 'defense'

    def _optimize_photo(self):
        if not self.photo:
            return
        try:
            self.photo.seek(0)
            img = Image.open(self.photo)
            img = ImageOps.exif_transpose(img)
            if img.mode in ('RGBA', 'P'):
                img = img.convert('RGB')
            img.thumbnail((900, 900), Image.Resampling.LANCZOS)
            buffer = BytesIO()
            img.save(buffer, format='JPEG', quality=88, optimize=True)
            buffer.seek(0)
            base_name = self.photo.name.rsplit('/', 1)[-1].rsplit('.', 1)[0]
            self.photo.save(f"{base_name}.jpg", ContentFile(buffer.read()), save=False)
        except Exception:
            pass

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        if self.photo and not getattr(self.photo, '_committed', True):
            self._optimize_photo()
        super().save(*args, **kwargs)
        if is_new and not self.player_code:
            self.player_code = f"TPL8-{self.pk:03d}"
            TPLPlayer.objects.filter(pk=self.pk).update(player_code=self.player_code)

    def __str__(self):
        return f"{self.player_code or 'TPL8'} - {self.name} ({self.get_position_display()})"


class HeroContent(models.Model):
    title_label = models.CharField(
        max_length=120,
        default="Default Season '26 Hero",
        help_text="Internal preset name (e.g., Season '26 Hero, TPL Auction Special)"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Only one Hero Copy can be live on the landing page at a time."
    )

    # Top eyebrow & Malayalam identity
    eyebrow_badge = models.CharField(max_length=80, default="SEASON '26 OPEN")
    reg_number = models.CharField(max_length=80, default="KSYWB/YTHC/2024/2687")
    malayalam_tag = models.CharField(max_length=120, default="താഴപ്രക്കാരൻ")
    location_text = models.CharField(max_length=120, default="Thazhapra • Kerala")

    # Main headline
    headline_line_1 = models.CharField(max_length=80, default="PLAY LOUD.")
    headline_line_2 = models.CharField(max_length=80, default="STAY")
    headline_accent_word = models.CharField(
        max_length=60,
        default="united.",
        blank=True,
        help_text="Highlighted italic gold word at the end of line 2"
    )

    # Description & hashtags
    description = models.TextField(
        default="Not your average neighborhood club — United Thazhapra is where night-turf football, TPL matchdays, raw arts & culture, and a 24/7 youth lifeline squad collide under one crest."
    )
    hashtags = models.CharField(max_length=150, default="#weareone #weareunited", blank=True)

    # Primary & Secondary CTA Buttons
    primary_cta_text = models.CharField(max_length=60, default="TPL Season 8 Register")
    primary_cta_url = models.CharField(max_length=200, default="/tpl/")
    secondary_cta_text = models.CharField(max_length=60, default="Club Membership")
    secondary_cta_url = models.CharField(max_length=200, default="/apply/")

    # 4 Hero Metrics
    metric_1_value = models.CharField(max_length=20, default="500+")
    metric_1_label = models.CharField(max_length=40, default="Squad Members")
    metric_2_value = models.CharField(max_length=20, default="50+")
    metric_2_label = models.CharField(max_length=40, default="Fests & Cups")
    metric_3_value = models.CharField(max_length=20, default="TPL'26")
    metric_3_label = models.CharField(max_length=40, default="Football League")
    metric_4_value = models.CharField(max_length=20, default="100%")
    metric_4_label = models.CharField(max_length=40, default="United Spirit")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_active', '-updated_at']
        verbose_name = "Hero Copy Content"
        verbose_name_plural = "Hero Copy Contents"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.is_active:
            HeroContent.objects.exclude(pk=self.pk).filter(is_active=True).update(is_active=False)

    def __str__(self):
        status = "LIVE" if self.is_active else "Draft"
        return f"[{status}] {self.title_label}"
