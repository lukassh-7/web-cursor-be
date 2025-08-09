from django.core.management.base import BaseCommand
from payments.models import CreditPackage


class Command(BaseCommand):
    help = 'Create default credit packages'

    def handle(self, *args, **options):
        packages = [
            {
                'name': 'Starter Pack',
                'credits': 100,
                'price_cents': 999,  # $9.99
                'currency': 'USD'
            },
            {
                'name': 'Power User',
                'credits': 500,
                'price_cents': 3999,  # $39.99
                'currency': 'USD'
            },
            {
                'name': 'Professional',
                'credits': 1000,
                'price_cents': 6999,  # $69.99
                'currency': 'USD'
            },
            {
                'name': 'Enterprise',
                'credits': 5000,
                'price_cents': 29999,  # $299.99
                'currency': 'USD'
            }
        ]

        for package_data in packages:
            package, created = CreditPackage.objects.get_or_create(
                name=package_data['name'],
                defaults=package_data
            )
            
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Created credit package: {package.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Credit package already exists: {package.name}')
                )
