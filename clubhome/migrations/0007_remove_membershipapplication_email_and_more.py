# Generated manually for clubhome

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('clubhome', '0006_membershipapplication_other_blood_and_more'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='membershipapplication',
            name='email',
        ),
        migrations.AddField(
            model_name='membershipapplication',
            name='participate_in_tpl',
            field=models.BooleanField(default=False, help_text='Interested in Thazhapra Football League?'),
        ),
    ]
