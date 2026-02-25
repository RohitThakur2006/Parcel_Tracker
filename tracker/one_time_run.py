from django.utils import timezone
from .models import Package, Checkpoint
from .scraper import track_aftership_ultimate
from datetime import datetime

def determine_status_type(message):
    """Calculates status type for UI icons."""
    if not message:
        return "In Transit"
    msg_lower = message.lower()
    if "deliver" in msg_lower:
        return "Delivered"
    elif "delay" in msg_lower or "exception" in msg_lower or "fail" in msg_lower or "held" in msg_lower:
        return "Delayed"
    else:
        return "In Transit"

def fetch_and_process_tracking(tracking_number, package_instance=None):
    print(f"Starting one-time scrape for : {tracking_number}")

    scraped_data = track_aftership_ultimate(tracking_number)

    # 1. If scraper crashed entirely and returned nothing
    if not scraped_data:
        return {"error": "Could not fetch tracking data at this time. "}
    
    # 2. MACRO-RETRY LOGIC: If scraper explicitly returned our error dictionary
    if "error" in scraped_data:
        print(f"⚠️ Scraper reported an error: {scraped_data['error']}")
        if package_instance:
            package_instance.error_retry_count += 1
            package_instance.save()
            print(f"📈 Incremented error_retry_count to {package_instance.error_retry_count}")
        # Stop here and return the error back to the view/bot
        return scraped_data 
    
    # 3. SUCCESS STATE: Reset counter and update database
    if package_instance: 
        # The circuit breaker reset!
        package_instance.error_retry_count = 0 
        package_instance.courier_name = scraped_data.get("courier_service_name")
        package_instance.last_checked_at = timezone.now()
        package_instance.save()

        raw_date = scraped_data.get("date_time")
        try: 
            parsed_date = datetime.strptime(raw_date, "%b %d %Y %I:%M %p")
            clean_scan_time = timezone.make_aware(parsed_date)
        except (ValueError, TypeError):
            clean_scan_time = timezone.now()

        calculated_status = determine_status_type(scraped_data.get("latest_update"))

        Checkpoint.objects.get_or_create(
            package=package_instance,
            scan_time=clean_scan_time,
            message=scraped_data.get("latest_update"),
            defaults={
                'location': scraped_data.get("location"),
                'status_type': calculated_status,
                'expected_delivery': scraped_data.get("expected_delivery")
            }
        )
    print("Saved Tracking Data To The Database")
    return scraped_data