from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import Profile

class Command(BaseCommand):
    help = "Créer automatiquement un compte admin"

    def handle(self, *args, **kwargs):
        if not User.objects.filter(username="admin").exists():
            user = User.objects.create_user(
                username="admin",
                email="admin@example.com",
                password="admin123"
            )
            user.profile.role = "admin"
            user.profile.save()
            self.stdout.write(self.style.SUCCESS("Compte admin créé : admin / admin123"))
        else:
            self.stdout.write(self.style.WARNING("Un compte admin existe déjà."))
