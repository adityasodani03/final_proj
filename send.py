import os
import re
import sys
import time
from twilio.rest import Client
from dotenv import load_dotenv

load_dotenv()

# Twilio credentials
twilio_sid = os.getenv('TWILIO_ACCOUNT_SID')
twilio_token = os.getenv('TWILIO_AUTH_TOKEN')

# Support either a single number or multiple numbers (CSV/semicolon/newline separated)
single_number = os.getenv('MY_PHONE_NUMBER')
multi_numbers = os.getenv('MY_PHONE_NUMBERS')

numbers = []
if multi_numbers:
    parts = re.split(r"[;,\n]+", multi_numbers)
    numbers = [p.strip() for p in parts if p.strip()]
elif single_number:
    # Allow comma-separated single env entry too
    parts = re.split(r"[;,\n]+", single_number)
    numbers = [p.strip() for p in parts if p.strip()]

if not numbers:
    print("No recipient numbers set. Add MY_PHONE_NUMBERS or MY_PHONE_NUMBER to your .env or environment.")
    print("Example in .env: MY_PHONE_NUMBERS=+1234567890,+1987654321")
    sys.exit(1)

if not twilio_sid or not twilio_token:
    print("Twilio credentials not set. Add TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN to your .env or environment.")
    print("Example in .env: TWILIO_ACCOUNT_SID=ACxxx\nTWILIO_AUTH_TOKEN=your_token_here")
    sys.exit(1)

# Optional message body and send delay
message_body = os.getenv('MY_MESSAGE', 'hi world!')
delay_sec = float(os.getenv('SEND_DELAY_SECONDS', '0'))
from_whatsapp_number = os.getenv('FROM_WHATSAPP_NUMBER', 'whatsapp:+14155238886')

# Normalize and dedupe recipient list (preserve order)
seen = set()
unique_numbers = []
for n in numbers:
    s = re.sub(r"\s+", "", n)
    if not s:
        continue
    if not s.startswith('+'):
        s = '+' + s
    if s not in seen:
        seen.add(s)
        unique_numbers.append(s)

client = Client(twilio_sid, twilio_token)

success = 0
failed = 0
for idx, n in enumerate(unique_numbers, start=1):
    to_whatsapp_number = 'whatsapp:' + n
    try:
        msg = client.messages.create(body=message_body,
                                     from_=from_whatsapp_number,
                                     to=to_whatsapp_number)
        success += 1
        print(f"[{idx}/{len(unique_numbers)}] Sent to {to_whatsapp_number}: SID={getattr(msg, 'sid', 'unknown')}")
    except Exception as exc:
        failed += 1
        print(f"[{idx}/{len(unique_numbers)}] Failed to send to {to_whatsapp_number}: {exc}")
    if delay_sec > 0 and idx < len(unique_numbers):
        time.sleep(delay_sec)

print(f"Done. Success: {success}, Failed: {failed}, Total: {len(unique_numbers)}")