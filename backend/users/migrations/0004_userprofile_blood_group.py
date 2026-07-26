from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0003_userprofile_profile_photo"),
    ]

    operations = [
        migrations.AddField(
            model_name="userprofile",
            name="blood_group",
            field=models.CharField(
                blank=True,
                choices=[
                    ("O-", "O-"),
                    ("O+", "O+"),
                    ("A-", "A-"),
                    ("A+", "A+"),
                    ("B-", "B-"),
                    ("B+", "B+"),
                    ("AB-", "AB-"),
                    ("AB+", "AB+"),
                ],
                help_text="Optional blood group for donor matching",
                max_length=3,
                null=True,
            ),
        ),
    ]