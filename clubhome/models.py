from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User


class MembershipApplication(models.Model):
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.TextField(blank=True)
    photo = models.ImageField(upload_to='member_photos/', null=True, blank=True)


    submitted_at = models.DateTimeField(auto_now_add=True)


    payment_status = models.BooleanField(default=False) # True if payment verified
    is_verified_by_admin = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False)


    remarks = models.TextField(blank=True, null=True)


    def __str__(self):
        return f"{self.full_name} <{self.email}>"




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
