from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def backfill_client_users(apps, schema_editor):
    ChatRoom = apps.get_model("chat", "ChatRoom")
    Gig = apps.get_model("gigs", "Gig")
    Profile = apps.get_model("profiles", "Profile")

    for room in ChatRoom.objects.filter(gig_id__isnull=False).iterator():
        talent_user_id = Gig.objects.filter(
            pk=room.gig_id
        ).values_list(
            "talent__profile__user_id",
            flat=True,
        ).first()
        if talent_user_id is None:
            continue

        client_user_ids = list(
            Profile.objects.filter(
                chat_rooms=room,
                user_id__isnull=False,
            ).exclude(
                user_id=talent_user_id,
            ).values_list(
                "user_id",
                flat=True,
            ).distinct()
        )
        if len(client_user_ids) == 1:
            ChatRoom.objects.filter(pk=room.pk).update(
                client_user_id=client_user_ids[0]
            )


class Migration(migrations.Migration):
    dependencies = [
        ("chat", "0002_chatroom_gig"),
        (
            "profiles",
            "0013_profile_document_id_profile_onboarding_complete_and_more",
        ),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="chatroom",
            name="client_user",
            field=models.ForeignKey(
                blank=True,
                help_text="User who created the chat room",
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="created_chat_rooms",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.RunPython(
            backfill_client_users,
            migrations.RunPython.noop,
        ),
    ]
