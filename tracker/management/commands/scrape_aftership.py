from django.core.management.base import BaseCommand
from tracker.one_time_run import fetch_and_process_tracking
from tracker.models import User, Package, Checkpoint

class Command(BaseCommand):
    help = 'Test the scraper and database saving'

    def handle(self, *args, **kwargs):
        self.stdout.write("🚀 Setting up test data...")
        
        # 1. Create a dummy user just for this test
        test_user, created = User.objects.get_or_create(username="test_tracker_bot")
        
        # 2. Create a test package linked to that user
        tracking_number = "20554316190951"
        test_package, created = Package.objects.get_or_create(
            user=test_user, 
            tracking_number=tracking_number,
            defaults={'custom_name': "My Test Parcel"}
        )
        
        self.stdout.write(f"📦 Running scraper for: {tracking_number}")
        
        # 3. Run the function! We pass BOTH the number and the package instance
        result = fetch_and_process_tracking(tracking_number, test_package)
        
        self.stdout.write("\n✅ --- SCRAPER DICTIONARY ---")
        self.stdout.write(str(result))
        
        # 4. Let's ask the database what it actually saved
        self.stdout.write("\n🗄️ --- DATABASE CHECK ---")
        checkpoints = Checkpoint.objects.filter(package=test_package)
        self.stdout.write(f"Total Checkpoints saved: {checkpoints.count()}")
        
        for cp in checkpoints:
            self.stdout.write(f" -> {cp.scan_time}: {cp.message} | Location: {cp.location} | Expected: {cp.expected_delivery}")