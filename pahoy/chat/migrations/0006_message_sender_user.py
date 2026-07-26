from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def copy_profile_senders_to_users(apps, schema_editor):
    Message = apps.get_model("chat", "Message")
    Profile = apps.get_model("profiles", "Profile")

    profile_ids = Message.objects.values_list("sender_id", flat=True)
    profile_user_ids = dict(
        Profile.objects.filter(id__in=profile_ids).values_list(
            "id",
            "user_id",
        )
    )
    unresolved_message_ids = []

    for message in Message.objects.all().iterator():
        user_id = profile_user_ids.get(message.sender_id)
        if user_id is None:
            unresolved_message_ids.append(str(message.id))
            continue
        Message.objects.filter(pk=message.pk).update(
            user_sender_id=user_id,
        )

    if unresolved_message_ids:
        raise RuntimeError(
            "Cannot migrate Message.sender values without a related User: "
            + ", ".join(unresolved_message_ids)
        )


def copy_user_senders_to_profiles(apps, schema_editor):
    Message = apps.get_model("chat", "Message")
    Profile = apps.get_model("profiles", "Profile")
    user_profile_ids = dict(
        Profile.objects.filter(user_id__isnull=False).values_list(
            "user_id",
            "id",
        )
    )
    unresolved_message_ids = []

    for message in Message.objects.all().iterator():
        profile_id = user_profile_ids.get(message.user_sender_id)
        if profile_id is None:
            unresolved_message_ids.append(str(message.id))
            continue
        Message.objects.filter(pk=message.pk).update(
            sender_id=profile_id,
        )

    if unresolved_message_ids:
        raise RuntimeError(
            "Cannot reverse Message.sender values without a related Profile: "
            + ", ".join(unresolved_message_ids)
        )


class Migration(migrations.Migration):
    dependencies = [
        ("chat", "0005_message_contract"),
        (
            "profiles",
            "0013_profile_document_id_profile_onboarding_complete_and_more",
        ),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="message",
            name="user_sender",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.DO_NOTHING,
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.RunPython(
            copy_profile_senders_to_users,
            copy_user_senders_to_profiles,
        ),
        migrations.AlterField(
            model_name="message",
            name="user_sender",
            field=models.ForeignKey(
                help_text="User who sent the message",
                on_delete=django.db.models.deletion.DO_NOTHING,
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.RemoveField(
            model_name="message",
            name="sender",
        ),
        migrations.RenameField(
            model_name="message",
            old_name="user_sender",
            new_name="sender",
        ),
    ]
