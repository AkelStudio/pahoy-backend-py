from decimal import Decimal

from django.db import IntegrityError, transaction
from django.test import TestCase
from rest_framework.test import APIClient

from accounts.models import User
from gigs.models import Gig
from contracts.models import Contract

from .models import ChatRoom, Message
from .serializers import ChatRoomSerializer, MessageSerializer


class ChatRoomCreateViewTests(TestCase):
    def setUp(self):
        self.client_user = User.objects.create_user(
            username="create-client",
            email="create-client@example.com",
            password="password123",
        )
        self.talent_user = User.objects.create_user(
            username="create-talent",
            email="create-talent@example.com",
            password="password123",
        )
        self.gig = Gig.objects.create(
            talent=self.talent_user.profile.talentprofile,
            name="Create a room gig",
            description="A gig for room creation",
            price=Decimal("150.00"),
        )
        self.api_client = APIClient()

    def test_create_room_assigns_creator_gig_and_participants(self):
        self.api_client.force_authenticate(user=self.client_user)

        response = self.api_client.post(
            "/api/chat/rooms/create/",
            {"name": "New gig conversation", "gig": str(self.gig.id)},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        room = ChatRoom.objects.get(id=response.data["id"])
        self.assertEqual(room.client_user, self.client_user)
        self.assertEqual(room.gig, self.gig)
        self.assertCountEqual(
            room.participants.values_list("id", flat=True),
            [self.client_user.id, self.talent_user.id],
        )
        self.assertEqual(response.data["client_user"], self.client_user.id)
        self.assertEqual(response.data["gig"], self.gig.id)
        self.assertCountEqual(
            response.data["participants"],
            [self.client_user.id, self.talent_user.id],
        )

    def test_create_room_requires_a_valid_gig(self):
        self.api_client.force_authenticate(user=self.client_user)

        missing_gig_response = self.api_client.post(
            "/api/chat/rooms/create/",
            {"name": "Missing gig"},
            format="json",
        )
        invalid_gig_response = self.api_client.post(
            "/api/chat/rooms/create/",
            {"gig": "00000000-0000-0000-0000-000000000000"},
            format="json",
        )

        self.assertEqual(missing_gig_response.status_code, 400)
        self.assertIn("gig", missing_gig_response.data)
        self.assertEqual(invalid_gig_response.status_code, 400)
        self.assertIn("gig", invalid_gig_response.data)

    def test_create_room_is_idempotent_for_same_client_and_gig(self):
        self.api_client.force_authenticate(user=self.client_user)

        first_response = self.api_client.post(
            "/api/chat/rooms/create/",
            {"name": "Original name", "gig": str(self.gig.id)},
            format="json",
        )
        retry_response = self.api_client.post(
            "/api/chat/rooms/create/",
            {"name": "Changed name", "gig": str(self.gig.id)},
            format="json",
        )

        self.assertEqual(first_response.status_code, 201)
        self.assertEqual(retry_response.status_code, 200)
        self.assertEqual(
            retry_response.data["id"],
            first_response.data["id"],
        )
        self.assertEqual(retry_response.data["name"], "Original name")
        self.assertEqual(ChatRoom.objects.filter(gig=self.gig).count(), 1)

    def test_different_clients_can_create_rooms_for_same_gig(self):
        self.api_client.force_authenticate(user=self.client_user)
        first_response = self.api_client.post(
            "/api/chat/rooms/create/",
            {"gig": str(self.gig.id)},
            format="json",
        )

        other_client = User.objects.create_user(
            username="another-client",
            email="another-client@example.com",
            password="password123",
        )
        self.api_client.force_authenticate(user=other_client)
        second_response = self.api_client.post(
            "/api/chat/rooms/create/",
            {"gig": str(self.gig.id)},
            format="json",
        )

        self.assertEqual(first_response.status_code, 201)
        self.assertEqual(second_response.status_code, 201)
        self.assertNotEqual(
            first_response.data["id"],
            second_response.data["id"],
        )
        self.assertEqual(ChatRoom.objects.filter(gig=self.gig).count(), 2)
        second_room = ChatRoom.objects.get(id=second_response.data["id"])
        self.assertCountEqual(
            second_room.participants.values_list("id", flat=True),
            [other_client.id, self.talent_user.id],
        )

    def test_create_room_rejects_self_owned_gig(self):
        self.api_client.force_authenticate(user=self.talent_user)

        response = self.api_client.post(
            "/api/chat/rooms/create/",
            {"gig": str(self.gig.id)},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("gig", response.data)
        self.assertFalse(
            ChatRoom.objects.filter(gig=self.gig).exists()
        )

    def test_database_rejects_duplicate_gig_client_pair(self):
        ChatRoom.objects.create(
            name="Existing room",
            client_user=self.client_user,
            gig=self.gig,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                ChatRoom.objects.create(
                    name="Duplicate room",
                    client_user=self.client_user,
                    gig=self.gig,
                )

    def test_create_room_requires_authentication(self):
        response = self.api_client.post(
            "/api/chat/rooms/create/",
            {"gig": str(self.gig.id)},
            format="json",
        )

        self.assertEqual(response.status_code, 401)


class ChatRoomGigRelationTests(TestCase):
    def setUp(self):
        self.client_user = User.objects.create_user(
            username="chat-client",
            email="chat-client@example.com",
            password="password123",
        )
        self.user = User.objects.create_user(
            username="chat-talent",
            email="chat-talent@example.com",
            password="password123",
        )
        self.talent = self.user.profile.talentprofile
        self.gig = Gig.objects.create(
            talent=self.talent,
            name="Design gig",
            description="A design service",
            price=Decimal("100.00"),
        )
        self.room = ChatRoom.objects.create(
            name="Design conversation",
            client_user=self.client_user,
            gig=self.gig,
        )
        self.room.participants.add(self.client_user, self.user)

    def test_chat_room_registers_client_creator(self):
        self.room.refresh_from_db()

        self.assertEqual(self.room.client_user, self.client_user)
        self.assertEqual(self.room.client_user_id, self.client_user.id)

    def test_chat_room_serializer_returns_gig_id(self):
        data = ChatRoomSerializer(self.room).data

        self.assertEqual(data["client_user"], self.client_user.id)
        self.assertEqual(data["gig"], self.gig.id)
        self.assertCountEqual(
            data["participants"],
            [self.client_user.id, self.user.id],
        )
        self.assertCountEqual(
            data["participant_names"],
            [self.client_user.username, self.user.username],
        )
        self.assertNotIn("contract", data)

    def test_chat_room_list_uses_user_participants(self):
        api_client = APIClient()
        api_client.force_authenticate(user=self.user)

        response = api_client.get("/api/chat/rooms/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["id"],
            str(self.room.id),
        )

        outsider = User.objects.create_user(
            username="chat-outsider",
            email="chat-outsider@example.com",
            password="password123",
        )
        api_client.force_authenticate(user=outsider)

        response = api_client.get("/api/chat/rooms/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 0)

    def test_chat_room_allows_no_gig(self):
        room = ChatRoom.objects.create(name="Unlinked room")

        self.assertIsNone(room.gig)

    def test_message_contract_is_optional_and_serialized(self):
        message = Message.objects.create(
            room=self.room,
            sender=self.user,
            content="Message without a contract",
        )

        self.assertIsNone(message.contract)
        self.assertFalse(MessageSerializer().fields["contract"].required)
        self.assertTrue(MessageSerializer().fields["contract"].allow_null)
        serialized_message = MessageSerializer(message).data
        self.assertIsNone(serialized_message["contract"])
        self.assertEqual(serialized_message["sender"], self.user.id)
        self.assertEqual(
            serialized_message["sender_username"],
            self.user.username,
        )

        contract = Contract.objects.create(
            gig=self.gig,
            client=self.client_user.profile.clientprofile,
            status=Contract.Status.ACTIVE,
            price=Decimal("100.00"),
            price_type=Contract.Price.FIXED,
        )
        linked_message = Message.objects.create(
            room=self.room,
            contract=contract,
            sender=self.user,
            content="Message linked to a contract",
        )

        self.assertEqual(linked_message.contract, contract)
        self.assertEqual(
            MessageSerializer(linked_message).data["contract"],
            contract.id,
        )

    def test_message_sync_uses_authenticated_user_as_sender(self):
        api_client = APIClient()
        api_client.force_authenticate(user=self.user)

        response = api_client.post(
            f"/api/chat/rooms/{self.room.id}/messages/",
            {
                "room": str(self.room.id),
                "content": "Message from the authenticated user",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        message = Message.objects.get(id=response.data["id"])
        self.assertEqual(message.sender, self.user)
        self.assertEqual(response.data["sender"], self.user.id)
        self.assertEqual(response.data["sender_username"], self.user.username)
