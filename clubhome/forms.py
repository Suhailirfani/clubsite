from django import forms
from .models import MembershipApplication


class MembershipApplicationForm(forms.ModelForm):
    class Meta:
        model = MembershipApplication
        fields = ['full_name', 'email', 'phone', 'address','photo']