import os
import requests
from dotenv import load_dotenv
from gmail_client import connect_to_gmail, fetch_unread_emails

load_dotenv()

# Telegram Bot Config
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
API_URL = os.getenv("API_URL") # Your FastAPI ML model

def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }
    requests.post(url, json=payload)

def process_emails():
    mail = connect_to_gmail()
    emails = fetch_unread_emails(mail)
    
    for e in emails:
        # Call FastAPI ML endpoint
        payload = {"text": e['body']}
        response = requests.post(API_URL, json=payload).json()
        
        label = response['prediction']
        confidence = response['confidence']
        
        # If spam, send Telegram alert
        if label == "spam":
            message = f"🚨 SPAM ALERT!\nFrom: {e['from']}\nSubject: {e['subject']}\nConfidence: {confidence}"
            send_telegram_message(message)
            print("Sent spam alert:", e['subject'])
        else:
            print("Not spam:", e['subject'])

if __name__ == "__main__":
    process_emails()
