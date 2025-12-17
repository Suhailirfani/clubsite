# Generated manually for clubhome

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('clubhome', '0007_remove_membershipapplication_email_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='membershipapplication',
            name='date_of_birth',
            field=models.DateField(blank=True, help_text='Date of Birth', null=True),
        ),
    ]
