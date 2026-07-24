from django.apps import AppConfig


class AccountsConfig(AppConfig):
    name = 'accounts'
    label = 'accounts'  # Explicit app_label for proper app registration

    def ready(self):
        import accounts.signals
