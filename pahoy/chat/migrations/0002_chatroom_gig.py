from django.db import migrations, models
import django.db.models.deletion


def copy_contract_gigs_to_chat_rooms(apps, schema_editor):
    ChatRoom = apps.get_model("chat", "ChatRoom")
    Contract = apps.get_model("contracts", "Contract")

    for room in ChatRoom.objects.exclude(contract_id=None).iterator():
        gig_id = Contract.objects.filter(
            pk=room.contract_id
        ).values_list("gig_id", flat=True).first()
        if gig_id is not None:
            ChatRoom.objects.filter(pk=room.pk).update(gig_id=gig_id)


class Migration(migrations.Migration):
    dependencies = [
        ("chat", "0001_initial"),
        ("contracts", "0005_alter_contract_status"),
        (
            "gigs",
            "0006_remove_gig_images_uris_gig_gig_secong_img_and_more",
        ),
        (
            "profiles",
            "0013_profile_document_id_profile_onboarding_complete_and_more",
        ),
    ]

    operations = [
        migrations.RemoveIndex(
            model_name="chatroom",
            name="chat_chatro_contrac_6e036f_idx",
        ),
        migrations.AddField(
            model_name="chatroom",
            name="gig",
            field=models.ForeignKey(
                blank=True,
                help_text="Associated gig (required for gig-based rooms)",
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="chat_rooms",
                to="gigs.gig",
            ),
        ),
        migrations.RunPython(
            copy_contract_gigs_to_chat_rooms,
            migrations.RunPython.noop,
        ),
        migrations.RemoveField(
            model_name="chatroom",
            name="contract",
        ),
        migrations.AddIndex(
            model_name="chatroom",
            index=models.Index(
                fields=["gig"],
                name="chat_chatro_gig_id_b4492e_idx",
            ),
        ),
    ]
