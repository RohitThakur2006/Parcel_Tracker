from camoufox.sync_api import Camoufox
import random
import json


def check_and_clear_cloudflare(page):
    print("Scanning page for Cloudflare widget...")
    page.wait_for_timeout(3000)

    # Strategy 1: Find the Turnstile container and click inside its shadow DOM
    print("Looking for Turnstile instance container...")
    result = page.evaluate("""() => {
        const containers = document.querySelectorAll('[id^="TURNSTILE_INSTANCE_"]');
        for (const container of containers) {
            const shadow = container.shadowRoot;
            if (shadow) {
                const iframe = shadow.querySelector('iframe');
                if (iframe) {
                    try {
                        const iframeDoc = iframe.contentDocument || iframe.contentWindow.document;
                        const checkbox = iframeDoc && iframeDoc.querySelector('[type="checkbox"]');
                        if (checkbox) {
                            checkbox.click();
                            return 'clicked_checkbox_inside_iframe';
                        }
                        const rect = iframe.getBoundingClientRect();
                        return JSON.stringify({shadow_iframe: true, x: rect.left + rect.width/2, y: rect.top + rect.height/2});
                    } catch(e) {
                        const rect = iframe.getBoundingClientRect();
                        return JSON.stringify({shadow_iframe: true, x: rect.left + rect.width/2, y: rect.top + rect.height/2});
                    }
                }
                const children = Array.from(shadow.children).map(c => c.tagName + (c.id ? '#' + c.id : ''));
                return 'no_iframe_in_shadow, children: ' + children.join(', ');
            }
            const rect = container.getBoundingClientRect();
            return JSON.stringify({container_no_shadow: true, x: rect.left + 20, y: rect.top + rect.height / 2, id: container.id});
        }
        return 'no_turnstile_container_found';
    }""")

    print(f"Shadow DOM check: {result[:150] if len(result) > 150 else result}")

    if result.startswith('{"shadow_iframe"'):
        coords = json.loads(result)
        x, y = coords['x'], coords['y']
        print(f"Clicking Turnstile iframe at ({x:.0f}, {y:.0f})...")
        page.mouse.move(x, y, steps=random.randint(10, 20))
        page.wait_for_timeout(random.randint(200, 500))
        page.mouse.click(int(x), int(y), delay=random.randint(50, 150))
        page.wait_for_timeout(4000)
        return True

    if result.startswith('{"container_no_shadow"'):
        coords = json.loads(result)
        x, y = coords['x'], coords['y']
        print(f"Container has closed shadow DOM, clicking at ({x:.0f}, {y:.0f})...")
        page.mouse.move(x, y, steps=random.randint(10, 20))
        page.wait_for_timeout(random.randint(200, 500))
        page.mouse.click(int(x), int(y), delay=random.randint(50, 150))
        page.wait_for_timeout(4000)
        return True

    # Fallback: wait longer and retry once
    print("Turnstile not resolved yet, waiting 5 more seconds and retrying...")
    page.wait_for_timeout(5000)
    result = page.evaluate("""() => {
        const containers = document.querySelectorAll('[id^="TURNSTILE_INSTANCE_"]');
        for (const container of containers) {
            const shadow = container.shadowRoot;
            if (shadow) {
                const iframe = shadow.querySelector('iframe');
                if (iframe) {
                    const rect = iframe.getBoundingClientRect();
                    return JSON.stringify({shadow_iframe: true, x: rect.left + rect.width/2, y: rect.top + rect.height/2});
                }
            }
            const rect = container.getBoundingClientRect();
            return JSON.stringify({container_no_shadow: true, x: rect.left + 20, y: rect.top + rect.height / 2, id: container.id});
        }
        return 'no_turnstile_container_found';
    }""")
    print(f"Retry check: {result[:150] if len(result) > 150 else result}")

    if result.startswith('{'):
        coords = json.loads(result)
        x, y = coords['x'], coords['y']
        print(f"Clicking at ({x:.0f}, {y:.0f}) on retry...")
        page.mouse.move(x, y, steps=random.randint(10, 20))
        page.wait_for_timeout(random.randint(200, 500))
        page.mouse.click(int(x), int(y), delay=random.randint(50, 150))
        page.wait_for_timeout(4000)
        return True

    print("\nCould not resolve Cloudflare automatically. Please click the checkbox manually.")
    input("Press Enter after completing the Cloudflare challenge...")
    return True


def track_aftership_ultimate(tracking_id):
    print("Launching stealthy Camoufox browser...")
    with Camoufox(headless=False, humanize=True) as browser:
        page = browser.new_page()
        try:
            page.goto("https://www.aftership.com/track", wait_until="domcontentloaded")

            tracking_input = page.get_by_placeholder("Tracking Number")
            tracking_input.wait_for(state="visible", timeout=10000)
            page.wait_for_timeout(random.randint(600, 1200))

            tracking_input.click()
            tracking_input.press_sequentially(tracking_id, delay=random.randint(100, 220))
            page.wait_for_timeout(random.randint(800, 1500))

            track_button = page.locator('button[data-test-id="track-button"]')
            track_button.wait_for(state="visible", timeout=10000)
            track_button.click(force=True)

            check_and_clear_cloudflare(page)

            page.locator('#checkpoints-container').or_(page.locator('text="Not found"')).first.wait_for(state="visible", timeout=60000)
            if page.locator('text="Not found"').is_visible():
                return {"error": "Invalid tracking number or not found on server."}

            expected_delivery = page.locator('span.text-gray-600').first.inner_text().strip()
            latest_checkpoint = page.locator('.checkpoint__detail').first
            latest_update = latest_checkpoint.locator('.font-semibold').inner_text()
            raw_time_location = latest_checkpoint.locator('.text-gray-500').inner_text()

            try:
                courier_service_name = page.locator('div[slot="courier"] span').first.inner_text()
            except Exception:
                courier_service_name = "Unknown"

            parts = raw_time_location.split('·')
            date_time = parts[0].strip() if len(parts) > 0 else "Unknown"
            location = parts[1].strip() if len(parts) > 1 else "Unknown"

            return {
                "expected_delivery": expected_delivery,
                "latest_update": latest_update,
                "date_time": date_time,
                "location": location,
                "courier_service_name": courier_service_name
            }
        except Exception as e:
            print(f"Error: {e}")
            return {"error": str(e)}
