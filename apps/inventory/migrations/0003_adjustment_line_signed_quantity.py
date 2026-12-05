from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("inventory", "0002_initial"),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name="stockadjustmentline",
            name="adjustment_line_quantity_positive",
        ),
        migrations.AddConstraint(
            model_name="stockadjustmentline",
            constraint=models.CheckConstraint(
                condition=~models.Q(quantity=0),
                name="adjustment_line_quantity_nonzero",
            ),
        ),
    ]
