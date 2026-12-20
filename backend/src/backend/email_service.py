import multiprocessing
import smtplib
import ssl
from email.message import EmailMessage

from flask import current_app

def send_email(receiver, subject, text, host, port, sender, password):
    message = EmailMessage()
    message["From"] = sender
    message["To"] = receiver
    message["Subject"] = subject
    message.set_content(text)

    with smtplib.SMTP(host, port, timeout = 20) as server:
        server.starttls(context = ssl.create_default_context())
        server.login(sender, password)
        server.send_message(message)

def send_email_in_process(receiver, subject, text):
    host = current_app.config["SMTP_HOST"]
    port = current_app.config["SMTP_PORT"]
    sender = current_app.config["SMTP_USER"]
    password = current_app.config["SMTP_PASSWORD"]

    process = multiprocessing.Process(target = send_email, args = (receiver, subject, text, host, port, sender, password))
    process.start()
