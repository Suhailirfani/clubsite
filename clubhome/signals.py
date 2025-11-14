from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from django.utils.crypto import get_random_string
from .models import MembershipApplication, Member
from .models import MemberSettings


@receiver(post_save, sender=MembershipApplication)
def create_member_on_approval(sender, instance, created, **kwargs):
# Only proceed when application becomes approved
    if instance.is_approved:
# avoid creating duplicate Member
        if hasattr(instance, 'member'):
            return


# Create or reuse a User (by email)
        phone = instance.phone
        username = phone
        base_username = username
        i = 0
        if User.objects.filter(username=username).exists():
            username = f"{phone}_{instance.id}"


        password = get_random_string(8)
        user = User.objects.create_user(username=username, email=instance.email, password=password, first_name=instance.full_name)


        # Generate membership ID --------------------------------
        settings_obj = MemberSettings.objects.first()
        if not settings_obj:
            settings_obj = MemberSettings.objects.create(starting_id=1000)

        # Find the last member
        last_member = Member.objects.order_by('-id').first()

        if last_member:
            try:
                last_id = int(last_member.member_id)
                new_id = last_id + 1
            except:
                new_id = settings_obj.starting_id
        else:
            new_id = settings_obj.starting_id

        member_id = str(new_id)


        Member.objects.create(user=user, application=instance, member_id=member_id)


# Optionally: send email with credentials or password reset link
        try:
            user.email_user(
            subject='Welcome to the Club - Your Account Created',
            message=(f'Hi {instance.full_name},\n\nYour membership is approved.\n'
            f'Username: {user.username}\nPassword: {password}\nPlease change your password after login.'),
            )
        except Exception:
            pass