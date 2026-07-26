from collections import defaultdict

from django.db import migrations, models


def prepare_chatroom_uniqueness(apps, schema_editor):
    ChatRoom = apps.get_model("chat", "ChatRoom")
    Gig = apps.get_model("gigs", "Gig")
    Message = apps.get_model("chat", "Message")

    # Recover only unambiguous creators for legacy Gig-linked rooms.
    for room in ChatRoom.objects.filter(
        gig_id__isnull=False,
        client_user_id__isnull=True,
    ).iterator():
        owner_id = Gig.objects.filter(
            pk=room.gig_id,
        ).values_list(
            "talent__profile__user_id",
            flat=True,
        ).first()
        if owner_id is None:
            continue

        participant_ids = set(
            room.participants.values_list("id", flat=True)
        )
        client_ids = participant_ids - {owner_id}
        if len(client_ids) == 1:
            ChatRoom.objects.filter(pk=room.pk).update(
                client_user_id=client_ids.pop(),
            )

    keyed_rooms = defaultdict(list)
    rooms = ChatRoom.objects.filter(
        gig_id__isnull=False,
        client_user_id__isnull=False,
    ).order_by("created_at", "id")
    for room in rooms.iterator():
        keyed_rooms[(room.gig_id, room.client_user_id)].append(room)

    # Merge duplicate keyed rooms while preserving messages and memberships.
    for (gig_id, client_user_id), duplicate_rooms in keyed_rooms.items():
        if len(duplicate_rooms) < 2:
            continue

        canonical = duplicate_rooms[0]
        participant_ids = set(
            canonical.participants.values_list("id", flat=True)
        )
        merged_name = canonical.name
        merged_is_active = canonical.is_active
        for duplicate in duplicate_rooms[1:]:
            Message.objects.filter(
                room_id=duplicate.pk,
            ).update(room_id=canonical.pk)
            participant_ids.update(
                duplicate.participants.values_list("id", flat=True)
            )
            if not merged_name and duplicate.name:
                merged_name = duplicate.name
            merged_is_active = merged_is_active or duplicate.is_active
            duplicate.delete()

        canonical.name = merged_name
        canonical.is_active = merged_is_active
        canonical.save(update_fields=["name", "is_active"])
        canonical.participants.set(participant_ids)


class Migration(migrations.Migration):
    dependencies = [
        ("chat", "0006_message_sender_user"),
    ]

    operations = [
        migrations.RunPython(
            prepare_chatroom_uniqueness,
            migrations.RunPython.noop,
        ),
        migrations.AddConstraint(
            model_name="chatroom",
            constraint=models.UniqueConstraint(
                condition=(
                    models.Q(gig__isnull=False)
                    & models.Q(client_user__isnull=False)
                ),
                fields=("gig", "client_user"),
                name="unique_chatroom_gig_client",
            ),
        ),
    ]
