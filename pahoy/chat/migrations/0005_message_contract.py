import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("chat", "0004_chatroom_user_participants"),
        ("contracts", "0005_alter_contract_status"),
    ]

    operations = [
        migrations.AddField(
            model_name="message",
            name="contract",
            field=models.ForeignKey(
                blank=True,
                help_text="Optional contract associated with this message",
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="messages",
                to="contracts.contract",
            ),
        ),
    ]
