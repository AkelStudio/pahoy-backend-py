from django.conf import settings
from django.db import migrations, models


def copy_profile_participants_to_users(apps, schema_editor):
    ChatRoom = apps.get_model("chat", "ChatRoom")

    for room in ChatRoom.objects.all().iterator():
        user_ids = room.participants.filter(
            user_id__isnull=False,
        ).values_list("user_id", flat=True)
        room.user_participants.add(*user_ids)


def copy_user_participants_to_profiles(apps, schema_editor):
    ChatRoom = apps.get_model("chat", "ChatRoom")
    Profile = apps.get_model("profiles", "Profile")

    for room in ChatRoom.objects.all().iterator():
        profile_ids = Profile.objects.filter(
            user_id__in=room.user_participants.values_list("id", flat=True),
        ).values_list("id", flat=True)
        room.participants.add(*profile_ids)


class Migration(migrations.Migration):
    dependencies = [
        ("chat", "0003_chatroom_client_user"),
        (
            "profiles",
            "0013_profile_document_id_profile_onboarding_complete_and_more",
        ),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="chatroom",
            name="user_participants",
            field=models.ManyToManyField(
                related_name="chat_rooms",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.RunPython(
            copy_profile_participants_to_users,
            copy_user_participants_to_profiles,
        ),
        migrations.RemoveField(
            model_name="chatroom",
            name="participants",
        ),
        migrations.RenameField(
            model_name="chatroom",
            old_name="user_participants",
            new_name="participants",
        ),
    ]
