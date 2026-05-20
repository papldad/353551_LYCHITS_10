import medical.models
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('medical', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='doctor',
            name='phone',
            field=models.CharField(max_length=20, validators=[medical.models.validate_phone], verbose_name='Телефон'),
        ),
    ]