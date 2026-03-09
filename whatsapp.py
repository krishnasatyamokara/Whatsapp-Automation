import pandas as pd
import pywhatkit as kit
import time
from datetime import datetime
import numpy as np
import re

# ✅ Enable this to send actual messages
DRY_RUN = False  # Set to True for testing (won’t send messages)

# ✅ Google Sheet links (export as Excel)
files = {
    "calculator": "https://docs.google.com/spreadsheets/d/1mvtfxGWW4VwufzkNE3hc-UjxqWsMXHdFTzJ82SAaVVM/export?format=xlsx",
    "drafter": "https://docs.google.com/spreadsheets/d/1YnnY6R3uGNXg5eXhsWoDcpGX9cIg4OYw74gsWBS3u4g/export?format=xlsx",
    "chemistry lab coat": "https://docs.google.com/spreadsheets/d/1vPH6Af9T2vCVSTbFrW3xMfjQI4m6wBF4fSaF1UKWOYk/export?format=xlsx",
    "mechanical lab coat": "https://docs.google.com/spreadsheets/d/16nD5jydtc71DOUu2hR9Rz2k3iexNGLNt7Kl8-HJclHs/export?format=xlsx"
}

# ✅ Messages
messages = {
    "calculator": "Hello, I am from Campus Deals. Are you available to pick up your calculator tomorrow? Please come to the admin block at 8:30 AM or let us know your available time.",
    "drafter": "Hello, I am from Campus Deals. Are you available to pick up your drafter tomorrow? Please come to the admin block at 8:30 AM or let us know your available time.",
    "chemistry lab coat": "Hello, I am from Campus Deals. Are you available to pick up your chemistry lab coat tomorrow? Please come to the admin block at 8:30 AM or let us know your available time.",
    "mechanical lab coat": "Hello, I am from Campus Deals. Are you available to pick up your mechanical lab coat tomorrow? Please come to the admin block at 8:30 AM or let us know your available time."
}


def clean_phone(phone):
    """Cleans and formats phone numbers to +91XXXXXXXXXX"""
    try:
        # Handle NaN or empty values
        if pd.isna(phone) or str(phone).strip() == "":
            return None

        # Convert to string and remove unwanted characters
        phone = str(phone).strip()

        # Remove .0 if number came from Excel float
        if phone.endswith(".0"):
            phone = phone[:-2]

        # Remove any non-digit characters
        phone = re.sub(r"[^\d]", "", phone)

        # Add +91 if it's a 10-digit number
        if len(phone) == 10:
            return "+91" + phone

        # If number already starts with 91 and has 12 digits
        elif len(phone) == 12 and phone.startswith("91"):
            return "+" + phone

        # If number already has +91 prefix and is valid
        elif len(phone) == 13 and phone.startswith("+91"):
            return phone

        # Otherwise invalid
        return None

    except Exception as e:
        print(f"⚠️ Error cleaning phone {phone}: {e}")
        return None


# ------------------- MAIN SCRIPT -------------------
for item, url in files.items():
    print(f"\n============================================================")
    print(f"🔹 Processing: {item}")

    try:
        df = pd.read_excel(url)
    except Exception as e:
        print(f"❌ Failed to read {item}: {e}")
        continue

    # Normalize all column names
    df.columns = [str(c).strip().lower() for c in df.columns]

    # Find timestamp, phone, and status columns
    timestamp_col = next((c for c in df.columns if "timestamp" in c), None)
    phone_col = next((c for c in df.columns if "phone" in c), None)
    status_col = next((c for c in df.columns if "status" in c), None)

    if not all([timestamp_col, phone_col, status_col]):
        print(f"⚠️ Missing required columns in {item} file. Skipping...")
        continue

    # Normalize status column (case-insensitive)
    df[status_col] = df[status_col].astype(str).str.strip().str.lower().replace("nan", "")

    # Parse timestamps safely
    df[timestamp_col] = pd.to_datetime(df[timestamp_col], errors='coerce')
    df["year"] = df[timestamp_col].dt.year

    # Filter pending rows
    filtered_df = df[(df[status_col] == "") & (df["year"] == 2025)]
    print(f"✅ Found {len(filtered_df)} pending entries for {item}")

    valid_numbers = 0
    for _, row in filtered_df.iterrows():
        phone_raw = row[phone_col]
        phone_clean = clean_phone(phone_raw)

        if not phone_clean:
            print(f"⚠️ Skipping invalid phone: {phone_raw}")
            continue

        valid_numbers += 1
        message = messages[item]

        if DRY_RUN:
            print(f"Would send to {phone_clean} → {message[:50]}...")
        else:
            try:
                kit.sendwhatmsg_instantly(phone_no=phone_clean, message=message)
                print(f"✅ Message sent to {phone_clean}")
                time.sleep(8)  # delay between messages
            except Exception as e:
                print(f"❌ Failed to send to {phone_clean}: {e}")

    print(f"📱 Total valid numbers: {valid_numbers}")

print("\n🎯 Done! All files processed.")
