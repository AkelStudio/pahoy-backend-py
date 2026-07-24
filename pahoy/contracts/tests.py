from django.test import TestCase
from django.contrib.auth import get_user_model
from gigs.models import Gig
from clients.models import ClientProfile
from contracts.models import Contract
from chat.models import ChatRoom
from profiles.models import Profile
from talents.models import TalentProfile


User = get_user_model()


class ContractSignalTests(TestCase):
    """Test cases for contract signal handlers."""

    def setUp(self):
        """Set up test data."""
        # Create users
        self.client_user = User.objects.create_user(
            username='client_test',
            email='client@example.com',
            password='testpass123'
        )
        self.talent_user = User.objects.create_user(
            username='talent_test',
            email='talent@example.com',
            password='testpass123'
        )

        # Get profiles and related objects (created automatically by signals)
        self.client_profile = Profile.objects.get(user=self.client_user)
        self.talent_profile = Profile.objects.get(user=self.talent_user)
        
        # Get client and talent profiles (created automatically by signals)
        self.client_profile_obj = ClientProfile.objects.get(profile=self.client_profile)
        self.talent_profile_obj = TalentProfile.objects.get(profile=self.talent_profile)

        # Create a gig
        self.gig = Gig.objects.create(
            talent=self.talent_profile_obj,
            name='Test Gig',
            description='A test gig',
            images_uris=[],
            price=100.00,
            is_active=True,
            tags=[]
        )

    def test_chat_room_created_on_contract_creation(self):
        """Test that a chat room is automatically created when a contract is created."""
        # Verify no chat room exists initially
        self.assertEqual(ChatRoom.objects.count(), 0)

        # Create a contract
        contract = Contract.objects.create(
            gig=self.gig,
            client=self.client_profile_obj,
            status='Activo',
            price=100.00,
            price_type='F'
        )

        # Verify chat room was created
        self.assertEqual(ChatRoom.objects.count(), 1)
        
        # Verify the chat room is associated with the contract
        chat_room = ChatRoom.objects.get(contract=contract)
        self.assertEqual(chat_room.contract, contract)

    def test_chat_room_has_correct_participants(self):
        """Test that the chat room has client and talent as participants."""
        # Create a contract
        contract = Contract.objects.create(
            gig=self.gig,
            client=self.client_profile_obj,
            status='Activo',
            price=100.00,
            price_type='F'
        )

        # Get the chat room
        chat_room = ChatRoom.objects.get(contract=contract)
        
        # Verify participants
        participants = chat_room.participants.all()
        self.assertEqual(participants.count(), 2)
        self.assertIn(self.client_user, participants)
        self.assertIn(self.talent_user, participants)

    def test_chat_room_name_set_from_gig(self):
        """Test that the chat room name is automatically set from the gig name."""
        # Create a contract
        contract = Contract.objects.create(
            gig=self.gig,
            client=self.client_profile_obj,
            status='Activo',
            price=100.00,
            price_type='F'
        )

        # Get the chat room
        chat_room = ChatRoom.objects.get(contract=contract)
        
        # Verify the name is set from the gig
        self.assertEqual(chat_room.name, f"Chat: {self.gig.name}")

    def test_chat_room_not_created_on_contract_update(self):
        """Test that a new chat room is not created when a contract is updated."""
        # Create a contract
        contract = Contract.objects.create(
            gig=self.gig,
            client=self.client_profile_obj,
            status='Activo',
            price=100.00,
            price_type='F'
        )
        
        # Store initial chat room count
        initial_count = ChatRoom.objects.count()
        
        # Update the contract
        contract.price = 200.00
        contract.save()

        # Verify no new chat room was created
        self.assertEqual(ChatRoom.objects.count(), initial_count)

    def test_chat_room_retained_after_contract_status_change(self):
        """Test that the chat room is retained when contract status changes."""
        # Create a contract
        contract = Contract.objects.create(
            gig=self.gig,
            client=self.client_profile_obj,
            status='Activo',
            price=100.00,
            price_type='F'
        )
        
        # Get the chat room
        chat_room = ChatRoom.objects.get(contract=contract)
        chat_room_id = chat_room.id
        
        # Change contract status
        contract.status = 'Concluido'
        contract.save()

        # Verify chat room still exists
        self.assertEqual(ChatRoom.objects.count(), 1)
        self.assertEqual(ChatRoom.objects.get(id=chat_room_id).is_active, True)
