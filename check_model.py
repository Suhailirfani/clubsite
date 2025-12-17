import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'clubsite.settings')
django.setup()

from clubhome.models import MembershipApplication

# Try to access the model
try:
    fields = [f.name for f in MembershipApplication._meta.get_fields()]
    print("Model fields:", fields)
    print("\nModel check passed!")
except Exception as e:
    print("Error:", str(e))
    import traceback
    traceback.print_exc()
