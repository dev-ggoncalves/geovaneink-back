import logging

import resend
from django.conf import settings

logger = logging.getLogger(__name__)


def _from_address() -> str:
    addr = getattr(settings, "DEFAULT_FROM_EMAIL", "Geovane Ink <onboarding@resend.dev>")
    if "<" in addr:
        return addr
    return f"Geovane Ink <{addr}>"


def _send(params: dict) -> tuple[bool, str | None]:
    api_key = getattr(settings, "RESEND_API_KEY", "")
    if not api_key:
        msg = "RESEND_API_KEY não configurado."
        logger.warning("%s E-mail não enviado: %s", msg, params.get("to"))
        return False, msg
    resend.api_key = api_key
    try:
        resend.Emails.send(params, timeout=10)
        return True, None
    except TypeError:
        try:
            resend.Emails.send(params)
            return True, None
        except Exception as exc:
            msg = str(exc)
            logger.error("Falha ao enviar e-mail para %s: %s", params.get("to"), msg)
            return False, msg
    except Exception as exc:
        msg = str(exc)
        logger.error("Falha ao enviar e-mail para %s: %s", params.get("to"), msg)
        return False, msg


def quote_whatsapp_url(text: str) -> str:
    from urllib.parse import quote

    number = getattr(settings, "WHATSAPP_E164", "353838613064")
    return f"https://wa.me/{number}?text={quote(text)}"


def quote_image_url(quote) -> str:
    if not getattr(quote, "image", None):
        return ""
    try:
        url = quote.image.url
    except ValueError:
        return ""
    if url.startswith("http"):
        return url
    return url


def format_quote_text(quote) -> str:
    phone = quote.phone or "não informado"
    image_url = quote_image_url(quote)
    image_line = f"\nReferência: {image_url}" if image_url else ""
    return (
        f"Novo orçamento — Geovane Ink\n"
        f"Nome: {quote.name}\n"
        f"E-mail: {quote.email}\n"
        f"Telefone: {phone}\n\n"
        f"{quote.message}"
        f"{image_line}"
    )


def send_quote_to_studio(quote) -> tuple[bool, str | None]:
    body = format_quote_text(quote)
    wa = quote_whatsapp_url(body)
    image_url = quote_image_url(quote)
    image_html = (
        f'<p><strong>Referência:</strong> <a href="{image_url}">{image_url}</a></p>'
        f'<p><img src="{image_url}" alt="Referência" style="max-width:480px" /></p>'
        if image_url
        else ""
    )
    html = (
        f"<p><strong>Novo pedido de orçamento</strong></p>"
        f"<p><strong>Nome:</strong> {quote.name}<br>"
        f"<strong>E-mail:</strong> {quote.email}<br>"
        f"<strong>Telefone:</strong> {quote.phone or 'não informado'}</p>"
        f"<p>{quote.message.replace(chr(10), '<br>')}</p>"
        f"{image_html}"
        f"<p><a href=\"{wa}\">Abrir esta conversa no WhatsApp</a></p>"
    )
    return _send(
        {
            "from": _from_address(),
            "to": [settings.CONTACT_EMAIL],
            "subject": f"Orçamento: {quote.name}",
            "html": html,
            "text": f"{body}\n\nWhatsApp: {wa}",
        }
    )


def send_quote_reply_to_client(quote) -> tuple[bool, str | None]:
    html = (
        f"<p>Olá {quote.name},</p>"
        f"<p>Segue a resposta do seu orçamento na Geovane Ink:</p>"
        f"<p>{quote.reply_text.replace(chr(10), '<br>')}</p>"
        f"<p>Geovane Ink<br>@geovane.ink</p>"
    )
    return _send(
        {
            "from": _from_address(),
            "to": [quote.email],
            "subject": "Resposta ao seu orçamento — Geovane Ink",
            "html": html,
            "text": f"Olá {quote.name},\n\n{quote.reply_text}\n\nGeovane Ink",
        }
    )
