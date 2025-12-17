from django import forms
from .models import MembershipApplication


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