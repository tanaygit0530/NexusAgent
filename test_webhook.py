import requests
import sys

def test_whatsapp(message):
    url = "http://localhost:8000/webhooks/whatsapp"
    payload = {
        "From": "whatsapp:+1234567890",
        "Body": message,
        "MessageSid": "SM" + "x" * 32
    }
    
    print(f"Sending message: {message}")
    response = requests.post(url, data=payload)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")

if __name__ == "__main__":
    msg = "My laptop is not connecting to the office WiFi and I have an important meeting in 10 minutes!"
    if len(sys.argv) > 1:
        msg = " ".join(sys.argv[1:])
    test_whatsapp(msg)
