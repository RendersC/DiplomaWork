from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("analyses", "0001_initial")]
    operations = [
        migrations.AlterModelOptions(
            name="analysis",
            options={"ordering": ["-created_at"], "verbose_name_plural": "analyses"},
        ),
    ]
