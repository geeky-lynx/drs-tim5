import multiprocessing
import smtplib
import ssl
from email.message import EmailMessage

import logging

from flask import current_app

logger = logging.getLogger(__name__)

def send_email(receiver, subject, text, host, port, sender, username, password, starttls):
    message = EmailMessage()
    message["From"] = sender
    message["To"] = receiver
    message["Subject"] = subject
    message.set_content(text)

    try:

        with smtplib.SMTP(host, port, timeout = 20) as server:
            if starttls: 
                server.starttls(context = ssl.create_default_context())
            
            if username and password:
                server.login(sender, password)
            
            server.send_message(message)

    except(smtplib.SMTPException, OSError):
        logger.exception("Slanja imejla nije uspelo!")

def send_email_in_process(receiver, subject, text):
    host = current_app.config["SMTP_HOST"]
    port = current_app.config["SMTP_PORT"]
    sender = current_app.config["SMTP_USER"]
    username = current_app.config["SMTP_USER"]
    password = current_app.config["SMTP_PASSWORD"]
    sender = current_app.config["SMTP_FROM"]
    starttls = current_app.config["SMTP_STARTTLS"]

    if not host or not sender:
        current_app.logger.warning("SMTP nije konfigurisan!")
        return

    if bool(username) != bool(password):
        current_app.logger.warning("SMTP kredencijali nisu kompletni!")
        return 

    process = multiprocessing.get_context("spawn").Process(target=send_email, args=(receiver, subject, text, host, port, sender, username, password, starttls))

    try:
        process.start()
    except(OSError, RuntimeError):
        current_app.logger.exception("Pokretanje procesa za slanje imejla nije uspelo.")

    process = multiprocessing.Process(target = send_email, args = (receiver, subject, text, host, port, sender, password))
    process.start()
