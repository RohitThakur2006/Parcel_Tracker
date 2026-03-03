from playwright.sync_api import sync_playwright, TimeoutError
from playwright_stealth import Stealth
import os
import random
import requests
from groq import Groq
import time  

api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

def download_audio_from_url(audio_url, filename):
    print("Downloading audio file...")
    response = requests.get(audio_url)
    with open(filename, 'wb') as f:
        f.write(response.content)
    return filename

def track_aftership_ultimate(tracking_id):
    with Stealth().use_sync(sync_playwright()) as p:
        browser = p.chromium.launch(
            headless=False,
            channel="chrome",
            args=["--disable-blink-features=AutomationControlled"]
        )

        context = browser.new_context()
        page = context.new_page()

        # MASTER TRY BLOCK: Ensures the browser ALWAYS closes, no matter where it crashes
        try:
            print("🚀 Navigating to Aftership")
            page.goto("https://www.aftership.com/track")
            print("📦 Locating Tracking Input Box")
            tracking_input = page.get_by_placeholder("Tracking Number")
            tracking_input.wait_for(state="visible", timeout=12000)
            page.wait_for_timeout(random.randint(868, 2958))  
            
            print("🖱️ Moving mouse like a human to click on the Tracking Box")
            input_box = tracking_input.bounding_box()
            if input_box:
                in_x = input_box["x"] + input_box["width"]/2
                in_y = input_box["y"] + input_box["height"]/2
                page.mouse.move(in_x, in_y, steps=15)
            page.wait_for_timeout(random.randint(200, 500))
            page.mouse.click(in_x, in_y) 
            
            print("⌨️ Typing the Tracking Id like a human")
            tracking_input.press_sequentially(tracking_id, delay=random.randint(125, 180))
            page.wait_for_timeout(random.randint(650, 1453))
            
            print("🖱️ Clicking Track Button")
            track_button = page.locator('button:has-text("Track")').first
            button_box = track_button.bounding_box()
            if button_box:
                btn_x = button_box['x'] + button_box['width'] / 2
                btn_y = button_box['y'] + button_box['height'] / 2
                page.mouse.move(btn_x, btn_y, steps=15)
            page.wait_for_timeout(random.randint(100, 300))
            track_button.click()

            # Step 4: The CAPTCHA Interceptor
            print("🕵️‍♂️ Scanning for reCAPTCHA...")
            page.wait_for_timeout(4000) 
                
            if page.locator('iframe[title*="recaptcha"]').count() > 0:
                print("⚠️ CAPTCHA DETECTED! Deploying Whisper API...")
                checkbox_frame = page.frame_locator('iframe[title="reCAPTCHA"]').first
                page.wait_for_timeout(random.randint(600, 1500))
                checkbox_frame.locator('.recaptcha-checkbox-border').click()
                    
                print("🎧 Opening Audio Challenge...")
                challenge_frame = page.frame_locator('iframe[title*="recaptcha challenge"]').first
                audio_btn = challenge_frame.locator('#recaptcha-audio-button')
                    
                audio_btn.wait_for(state="visible", timeout=10000)
                page.wait_for_timeout(random.randint(500, 1000))
                audio_btn.click()
                    
                max_rounds = 3 
                    
                for round_num in range(max_rounds):
                    page.wait_for_timeout(2000)

                    # --- BULLETPROOF WIN CONDITIONS ---
                    # 1. Did the tracking data OR the "Not found" message appear?
                    if page.locator('#checkpoints-container').is_visible() or page.locator('text="Not found"').is_visible():
                        print("✅ Page loaded! We beat the CAPTCHA!")
                        break

                    # 2. Did the audio challenge POPUP specifically close? 
                    # (Notice we added the word 'challenge' here!)
                    if page.locator('iframe[title*="recaptcha challenge"]').count() == 0:
                        print("✅ CAPTCHA popup vanished! We must be through.")
                        break
                    # ----------------------------------

                    main_frame = page.frame_locator('iframe[title="reCAPTCHA"]').first
                    
                    # Try to get the green checkmark attribute
                    try:
                        is_checked = main_frame.locator('.recaptcha-checkbox').get_attribute('aria-checked', timeout=3000)
                    except Exception:
                        is_checked = "false"

                    if is_checked == "true":
                        print("✅ Green checkmark achieved! We beat the CAPTCHA!")
                        break
                    else:
                        print(f"🔄 CAPTCHA wanted audio challenge, starting round {round_num + 1}...")
                                            
                        challenge_frame = page.frame_locator('iframe[title*="recaptcha challenge"]').first
                        audio_url = challenge_frame.locator('#audio-source').get_attribute('src')
                        
                        print(f"📥 Downloading audio (Round {round_num + 1} of {max_rounds})...")
                        saved_audio = download_audio_from_url(audio_url, f"scraper_media/aftership_audio_{round_num}.mp3")
                            
                        if saved_audio:
                            print("🧠 Sending audio to OpenAI Whisper API...")
                            with open(saved_audio, "rb") as audio_file:
                                transcription = client.audio.transcriptions.create(
                                    model="whisper-large-v3", 
                                    file=audio_file
                                )
                            answer = transcription.text.strip()
                                
                            print(f"⌨️ Submitting AI answer like a human: {answer}")
                            input_box = challenge_frame.locator('#audio-response')
                            input_box.click()
                            page.wait_for_timeout(random.randint(200, 600))
                            input_box.press_sequentially(answer, delay=150)
                                
                            page.wait_for_timeout(random.randint(500, 1000))
                            challenge_frame.locator('#recaptcha-verify-button').click()
                            
                            # Give the page time to process the Verify click before looping
                            page.wait_for_timeout(4000)
            else:
                print("✅ No CAPTCHA detected. We slipped right through!")

            # Step 5: Extracting the Data
            print("📡 Extracting tracking details...")
            
            # INNER TRY BLOCK: Specifically for catching extraction failures (like an invalid tracking number)
            try:
                # 1. Wait for EITHER the success container OR the "Not found" text using .or_()
                page.locator('#checkpoints-container').or_(page.locator('text="Not found"')).first.wait_for(state="visible", timeout=15000)
                    
                # 2. Check if we got the "Not found" error
                if page.locator('text="Not found"').is_visible():
                    print("⚠️ Tracking number is invalid or not found!")
                    return {"error": "Invalid tracking number. Please check and try again!"}
                    
                # 3. If valid, grab the delivery date
                try:
                    expected_delivery = page.locator('span.text-gray-600').first.inner_text().strip()
                except Exception:
                    expected_delivery = "Unknown"
                    
                latest_checkpoint = page.locator('.checkpoint__detail').first
                latest_update = latest_checkpoint.locator('.font-semibold').inner_text()
                raw_time_location = latest_checkpoint.locator('.text-gray-500').inner_text()
                courier_service_name = page.locator('div[slot="courier"] span').first.inner_text()    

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
                print(f"⚠️ Could not find the text status: {e}. Taking a screenshot instead!")
                timestamp = int(time.time())
                filename = f"scraper_media/error_{tracking_id}_{timestamp}.png"
                page.screenshot(path=filename)
                return {"error": "Tracking data not found or timeout."}

        finally:
            print("🧹 Cleaning up and closing browser...")
            page.wait_for_timeout(2000)
            browser.close()