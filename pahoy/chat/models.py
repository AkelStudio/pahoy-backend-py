import uuid
from django.db import models
from django.core.validators import MinLengthValidator, MaxLengthValidator
from accounts.models import User
from contracts.models import Contract
from gigs.models import Gig
import os


def document_path(instance, filename):
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join(f'{instance.sender.id}/chats/', filename)


class ChatRoom(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
        )
    name = models.CharField(max_length=255, blank=True)
    participants = models.ManyToManyField(
        User,
        related_name="chat_rooms"
        )
    client_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name='created_chat_rooms',
        null=True,
        blank=True,
        help_text="User who created the chat room",
    )
    gig = models.ForeignKey(
        Gig,
        on_delete=models.CASCADE,
        related_name='chat_rooms',
        null=True,
        blank=True,
        help_text="Associated gig (required for gig-based rooms)",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['gig', 'client_user'],
                condition=(
                    models.Q(gig__isnull=False)
                    & models.Q(client_user__isnull=False)
                ),
                name='unique_chatroom_gig_client',
            ),
        ]
        indexes = [
            models.Index(fields=['gig']),
            models.Index(fields=['is_active']),
        ]


class Message(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    room = models.ForeignKey(
        ChatRoom,
        on_delete=models.CASCADE,
        related_name="messages",
        help_text="Chat room this message belongs to"
    )
    contract = models.ForeignKey(
        Contract,
        on_delete=models.SET_NULL,
        related_name="messages",
        null=True,
        blank=True,
        help_text="Optional contract associated with this message",
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.DO_NOTHING,
        help_text="User who sent the message"
    )
    attachment = models.FileField(
        upload_to=document_path,
        null=True,
        blank=True,
        help_text="Optional file attachment"
    )
    content = models.TextField(
        validators=[
            MinLengthValidator(1, "Message content cannot be empty"),
            MaxLengthValidator(
                10000,
                "Message content cannot exceed 10,000 characters",
            ),
        ],
        help_text="Message content (1-10,000 characters)"
    )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        help_text="When message was sent (second-level precision)"
    )

    class Meta:
        ordering = ['timestamp']
        indexes = [
            models.Index(fields=['room', 'timestamp']),
            models.Index(fields=['sender']),
        ]
        verbose_name = "Message"
        verbose_name_plural = "Messages"
