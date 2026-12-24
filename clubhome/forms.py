from datetime import date
from django import forms
from .models import MembershipApplication, TPLPlayer, HeroContent


class MembershipApplicationForm(forms.ModelForm):
    class Meta:
        model = MembershipApplication
        fields = ['full_name', 'date_of_birth', 'phone', 'address', 'photo', 'blood', 'other_blood', 'education', 'participate_in_tpl']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }
    
    def clean_photo(self):
        photo = self.cleaned_data.get('photo')
        if photo:
            # Check file size (50 KB = 50 * 1024 bytes)
            if photo.size > 50 * 1024:
                raise forms.ValidationError('Image file size must not exceed 50 KB. Please compress your image or choose a smaller file.')
        return photo
    
    def clean_phone(self):
        phone = self.cleaned_data.get("phone")

        qs = MembershipApplication.objects.filter(phone=phone)

        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)

        if qs.exists():
            raise forms.ValidationError(
                "This mobile number is already registered."
            )

        return phone


class TPLPlayerRegistrationForm(forms.ModelForm):
    class Meta:
        model = TPLPlayer
        fields = ['name', 'area', 'dob', 'membership_number', 'photo', 'position']
        labels = {
            'name': 'പേര് (Player Name)',
            'area': 'ഏരിയ (Area)',
            'dob': 'Date of Birth (DOB)',
            'membership_number': 'Membership Number',
            'photo': 'Player Photo',
            'position': 'Football Position',
        }
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'tpl-input',
                'placeholder': 'നിങ്ങളുടെ പേര് നൽകുക / Enter full name',
                'required': True,
            }),
            'area': forms.Select(attrs={
                'class': 'tpl-input tpl-select',
                'required': True,
            }),
            'dob': forms.DateInput(attrs={
                'type': 'date',
                'class': 'tpl-input',
                'required': True,
            }),
            'membership_number': forms.TextInput(attrs={
                'class': 'tpl-input',
                'placeholder': 'e.g. UT-1001',
                'required': True,
            }),
            'photo': forms.ClearableFileInput(attrs={
                'class': 'tpl-file-input',
                'accept': 'image/*',
                'required': True,
            }),
            'position': forms.Select(attrs={
                'class': 'tpl-input tpl-select',
                'required': True,
            }),
        }

    def clean_membership_number(self):
        mem_no = self.cleaned_data.get('membership_number', '').strip()
        if not mem_no:
            raise forms.ValidationError("Membership number is required.")
        qs = TPLPlayer.objects.filter(membership_number__iexact=mem_no)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError(
                "This Membership Number is already registered for TPL Season 8."
            )
        return mem_no

    def clean_dob(self):
        dob = self.cleaned_data.get('dob')
        if dob and dob >= date.today():
            raise forms.ValidationError("Please enter a valid Date of Birth in the past.")
        return dob

    def clean_photo(self):
        photo = self.cleaned_data.get('photo')
        if not photo:
            raise forms.ValidationError("Please upload a clear player photo for your TPL Player Card.")
        if hasattr(photo, 'size') and photo.size > 10 * 1024 * 1024:
            raise forms.ValidationError("Photo must be under 10 MB.")
        return photo


class HeroContentForm(forms.ModelForm):
    class Meta:
        model = HeroContent
        fields = [
            'title_label', 'is_active',
            'eyebrow_badge', 'reg_number', 'malayalam_tag', 'location_text',
            'headline_line_1', 'headline_line_2', 'headline_accent_word',
            'description', 'hashtags',
            'primary_cta_text', 'primary_cta_url',
            'secondary_cta_text', 'secondary_cta_url',
            'metric_1_value', 'metric_1_label',
            'metric_2_value', 'metric_2_label',
            'metric_3_value', 'metric_3_label',
            'metric_4_value', 'metric_4_label',
        ]
        widgets = {
            'title_label': forms.TextInput(attrs={'class': 'form-control', 'placeholder': "e.g. Season '26 TPL Launch"}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'eyebrow_badge': forms.TextInput(attrs={'class': 'form-control'}),
            'reg_number': forms.TextInput(attrs={'class': 'form-control'}),
            'malayalam_tag': forms.TextInput(attrs={'class': 'form-control'}),
            'location_text': forms.TextInput(attrs={'class': 'form-control'}),
            'headline_line_1': forms.TextInput(attrs={'class': 'form-control'}),
            'headline_line_2': forms.TextInput(attrs={'class': 'form-control'}),
            'headline_accent_word': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'hashtags': forms.TextInput(attrs={'class': 'form-control'}),
            'primary_cta_text': forms.TextInput(attrs={'class': 'form-control'}),
            'primary_cta_url': forms.TextInput(attrs={'class': 'form-control'}),
            'secondary_cta_text': forms.TextInput(attrs={'class': 'form-control'}),
            'secondary_cta_url': forms.TextInput(attrs={'class': 'form-control'}),
            'metric_1_value': forms.TextInput(attrs={'class': 'form-control'}),
            'metric_1_label': forms.TextInput(attrs={'class': 'form-control'}),
            'metric_2_value': forms.TextInput(attrs={'class': 'form-control'}),
            'metric_2_label': forms.TextInput(attrs={'class': 'form-control'}),
            'metric_3_value': forms.TextInput(attrs={'class': 'form-control'}),
            'metric_3_label': forms.TextInput(attrs={'class': 'form-control'}),
            'metric_4_value': forms.TextInput(attrs={'class': 'form-control'}),
            'metric_4_label': forms.TextInput(attrs={'class': 'form-control'}),
        }
