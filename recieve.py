from flask import Flask, request, redirect
from twilio.twiml.messaging_response import MessagingResponse

app = Flask(__name__)

@app.route("/whatsapp", methods=['GET', 'POST'])
def whatsapp_reply():
    resp = MessagingResponse()
    resp.message("Hello from Flask!")
    return str(resp)

if __name__ == "__main__":
    app.run(port=8000)