"""Transactional email templates. All dynamic values are HTML-escaped.

Wording here is operational (codes, receipts). It makes no business claims beyond what is
verified, and never says a booking is confirmed.
"""

from html import escape

from app.modules.notifications.email import EmailMessage

BRAND = "LUMORA — Elite Fitness & Lifestyle"
WHATSAPP_URL = "https://wa.me/971551612360"


def _html(body: str) -> str:
    return (
        '<div style="font-family:Arial,Helvetica,sans-serif;max-width:560px;margin:auto;'
        'color:#1c1917">'
        f'<p style="letter-spacing:.2em;font-size:12px;color:#78716c">{escape(BRAND)}</p>'
        f"{body}"
        '<p style="font-size:12px;color:#78716c">Questions? '
        f'<a href="{WHATSAPP_URL}">Message us on WhatsApp</a>.</p></div>'
    )


def otp_email(to: str, code: str, ttl_minutes: int) -> EmailMessage:
    text = (
        f"Your Lumora sign-in code is: {code}\n\n"
        f"It expires in {ttl_minutes} minutes and can be used once.\n"
        "If you didn't request this code, you can ignore this email.\n\n"
        f"{BRAND}"
    )
    html = _html(
        "<p>Your sign-in code is:</p>"
        f'<p style="font-size:28px;letter-spacing:.3em;font-weight:bold">{escape(code)}</p>'
        f"<p>It expires in {ttl_minutes} minutes and can be used once.</p>"
        "<p>If you didn't request this code, you can ignore this email.</p>"
    )
    return EmailMessage(to=to, subject="Your Lumora sign-in code", text=text, html=html)


def booking_received_email(to: str, full_name: str, reference: str) -> EmailMessage:
    first = full_name.split()[0] if full_name.split() else full_name
    text = (
        f"Hi {first},\n\n"
        f"We've received your personal training request (reference {reference}).\n"
        "A member of our team will contact you to discuss availability.\n"
        "Your booking is not confirmed until we contact you.\n\n"
        f"WhatsApp: {WHATSAPP_URL}\n\n{BRAND}"
    )
    html = _html(
        f"<p>Hi {escape(first)},</p>"
        "<p>We've received your personal training request "
        f"(reference <strong>{escape(reference)}</strong>).</p>"
        "<p>A member of our team will contact you to discuss availability. "
        "Your booking is <strong>not confirmed</strong> until we contact you.</p>"
    )
    return EmailMessage(
        to=to, subject=f"We've received your request ({reference})", text=text, html=html
    )
