from datetime import date

from django.db import migrations


def restore_monthly_vr_receipts(apps, schema_editor):
    VRMovement = apps.get_model('finance', 'VRMovement')
    credits = VRMovement.objects.filter(
        movement_type='CREDIT',
        description__startswith='Recebimento mensal de VR ',
        reference_month__isnull=False,
    )
    for movement in credits.iterator():
        if movement.reference_month == movement.date.replace(day=1):
            next_month = movement.date.month % 12 + 1
            next_year = movement.date.year + (1 if movement.date.month == 12 else 0)
            movement.reference_month = date(next_year, next_month, 1)
            movement.save(update_fields=['reference_month'])


class Migration(migrations.Migration):
    dependencies = [('finance', '0030_fix_vr_receipt_competence')]

    operations = [migrations.RunPython(restore_monthly_vr_receipts, migrations.RunPython.noop)]
