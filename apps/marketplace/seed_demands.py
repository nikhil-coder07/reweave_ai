"""
Seeds the marketplace with realistic buyer demand entries based on
real Tamil Nadu / Indian textile industry material needs.

Run with: python manage.py seed_marketplace
"""
from django.core.management.base import BaseCommand
from apps.marketplace.models import BuyerDemand


SEED_DEMANDS = [
    {
        'buyer_name': 'Tirupur Knitwear Recyclers',
        'material_needed': 'Cotton offcuts',
        'min_quantity_kg': 100,
        'max_quantity_kg': 500,
        'max_price_per_kg': 14,
        'location': 'Tirupur, Tamil Nadu',
        'notes': 'Sourcing cotton scraps for yarn re-spinning. Prefer minimal contamination.',
    },
    {
        'buyer_name': 'Erode Home Textiles Pvt Ltd',
        'material_needed': 'Cotton waste',
        'min_quantity_kg': 200,
        'max_quantity_kg': 800,
        'max_price_per_kg': 11,
        'location': 'Erode, Tamil Nadu',
        'notes': 'Bulk buyer for floor mat and rag manufacturing.',
    },
    {
        'buyer_name': 'Coimbatore Insulation Industries',
        'material_needed': 'Polyester scraps',
        'min_quantity_kg': 150,
        'max_quantity_kg': 600,
        'max_price_per_kg': 9,
        'location': 'Coimbatore, Tamil Nadu',
        'notes': 'Need polyester fiber waste for insulation batting production.',
    },
    {
        'buyer_name': 'Surat Synthetic Yarns',
        'material_needed': 'Polyester',
        'min_quantity_kg': 300,
        'max_quantity_kg': 1200,
        'max_price_per_kg': 10,
        'location': 'Surat, Gujarat',
        'notes': 'Recycled polyester for yarn blend production. Large volume buyer.',
    },
    {
        'buyer_name': 'Karur Home Furnishings Co-op',
        'material_needed': 'Poly-cotton blend',
        'min_quantity_kg': 80,
        'max_quantity_kg': 300,
        'max_price_per_kg': 13,
        'location': 'Karur, Tamil Nadu',
        'notes': 'For cushion cover and home textile production.',
    },
    {
        'buyer_name': 'Ludhiana Denim Works',
        'material_needed': 'Denim',
        'min_quantity_kg': 200,
        'max_quantity_kg': 700,
        'max_price_per_kg': 22,
        'location': 'Ludhiana, Punjab',
        'notes': 'Buying denim selvedge and offcuts for patchwork denim products.',
    },
    {
        'buyer_name': 'Salem Bag Manufacturers Cluster',
        'material_needed': 'Cotton canvas',
        'min_quantity_kg': 50,
        'max_quantity_kg': 250,
        'max_price_per_kg': 16,
        'location': 'Salem, Tamil Nadu',
        'notes': 'For tote bag and reusable packaging production.',
    },
    {
        'buyer_name': 'Solapur Textile Recyclers',
        'material_needed': 'Wool',
        'min_quantity_kg': 60,
        'max_quantity_kg': 200,
        'max_price_per_kg': 28,
        'location': 'Solapur, Maharashtra',
        'notes': 'Sourcing wool waste for blanket and pet bed manufacturing.',
    },
    {
        'buyer_name': 'Bhilwara Auto Component Textiles',
        'material_needed': 'Nylon',
        'min_quantity_kg': 100,
        'max_quantity_kg': 400,
        'max_price_per_kg': 12,
        'location': 'Bhilwara, Rajasthan',
        'notes': 'Need nylon waste for car seat filling and padding applications.',
    },
    {
        'buyer_name': 'Madurai Cleaning Products Co',
        'material_needed': 'Cotton rags',
        'min_quantity_kg': 30,
        'max_quantity_kg': 150,
        'max_price_per_kg': 8,
        'location': 'Madurai, Tamil Nadu',
        'notes': 'Bulk buyer for industrial wiping cloth production. Lower grade material acceptable.',
    },
]


class Command(BaseCommand):
    help = 'Seeds realistic buyer demand entries for marketplace matching demo'

    def handle(self, *args, **options):
        created_count = 0
        for entry in SEED_DEMANDS:
            obj, created = BuyerDemand.objects.get_or_create(
                buyer_name=entry['buyer_name'],
                material_needed=entry['material_needed'],
                defaults={**entry, 'is_seed_data': True, 'is_active': True}
            )
            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(
            f'✅ Seeded {created_count} buyer demand entries '
            f'({len(SEED_DEMANDS) - created_count} already existed)'
        ))