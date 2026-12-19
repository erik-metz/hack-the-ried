"""HackTheRied Quest mails: unsubscribe, Resend webhook and admin controls.

Unsubscribe answers 200 for unknown tokens as well, so it reveals nothing. The
Resend webhook is verified with the Svix scheme (HMAC-SHA256 over
"{svix-id}.{svix-timestamp}.{body}" with the base64 secret after "whsec_").
"""

import base64
import binascii
import hashlib
import hmac
import json
import logging
import time
from typing import Annotated, Literal

import quest_mailer
from dependencies import get_db_pool, verify_admin_key
from endpoints.quest import email_value
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field, field_validator
from quest_mailer import PgMailStore, ResendError, Settings

router = APIRouter(tags=["Quest"])
logger = logging.getLogger(__name__)

MAX_TOKEN_LENGTH = 256
SIGNATURE_TOLERANCE = 5 * 60
SUPPRESSING_EVENTS = {"email.bounced": "bounced", "email.complained": "complained"}


class UnsubscribeRequest(BaseModel):
    token: str = Field(min_length=1, max_length=MAX_TOKEN_LENGTH)


class ModeUpdate(BaseModel):
    mode: Literal["off", "dry-run", "live"]


class TestMailRequest(BaseModel):
    key: str = Field(min_length=1, max_length=40)
    segment: str | None = Field(default=None, max_length=40)
    to: str = Field(min_length=3, max_length=254)

    @field_validator("to")
    @classmethod
    def normalize_to(cls, value: str) -> str:
        return email_value(value)


async def unsubscribe_token(pool, token: str) -> dict:
    if 0 < len(token) <= MAX_TOKEN_LENGTH:
        async with pool.connection() as conn:
            await conn.execute(
                """UPDATE quest_participants
                   SET mail_unsubscribed_at = coalesce(mail_unsubscribed_at, now())
                   WHERE mail_token = %s""",
                (token,),
            )
    return {"success": True}


@router.post("/quest/mail/unsubscribe/{token}")
async def unsubscribe_one_click(token: str, pool=Depends(get_db_pool)):
    """RFC 8058 one-click target; the form body is ignored."""
    return await unsubscribe_token(pool, token)


@router.post("/quest/mail/unsubscribe")
async def unsubscribe(payload: UnsubscribeRequest, pool=Depends(get_db_pool)):
    return await unsubscribe_token(pool, payload.token)


def verify_svix(secret: str, headers, body: bytes, now: float | None = None) -> bool:
    """True when one of the v1 signatures matches and the timestamp is fresh."""
    msg_id = headers.get("svix-id")
    timestamp = headers.get("svix-timestamp")
    signatures = headers.get("svix-signature")
    if not msg_id or not timestamp or not signatures:
        return False
    try:
        sent = int(timestamp)
    except ValueError:
        return False
    now = time.time() if now is None else now
    if abs(now - sent) > SIGNATURE_TOLERANCE:
        return False
    try:
        key = base64.b64decode(secret.removeprefix("whsec_"), validate=True)
    except (binascii.Error, ValueError):
        logger.error("RESEND_WEBHOOK_SECRET ist kein gültiges whsec_-Geheimnis")
        return False
    signed = f"{msg_id}.{timestamp}.".encode() + body
    expected = base64.b64encode(hmac.new(key, signed, hashlib.sha256).digest())
    for entry in signatures.split():
        version, _, signature = entry.partition(",")
        if version == "v1" and hmac.compare_digest(signature.encode(), expected):
            return True
    return False


def hard_bounce(data: dict) -> bool:
    """Resend sends email.bounced for permanent rejections; respect an explicit type."""
    bounce = data.get("bounce") if isinstance(data.get("bounce"), dict) else {}
    kind = str(bounce.get("type") or "").lower()
    return kind not in ("transient", "soft", "temporary")


@router.post("/quest/mail/resend-webhook")
async def resend_webhook(request: Request, pool=Depends(get_db_pool)):
    secret = Settings.from_env().webhook_secret
    if not secret:
        raise HTTPException(503, "Webhook ist nicht konfiguriert.")
    body = await request.body()
    if not verify_svix(secret, request.headers, body):
        raise HTTPException(400, "Ungültige Signatur.")
    try:
        event = json.loads(body)
    except ValueError as error:
        raise HTTPException(400, "Ungültiger Inhalt.") from error
    if not isinstance(event, dict):
        raise HTTPException(400, "Ungültiger Inhalt.")
    kind = str(event.get("type") or "unknown")[:64]
    data = event.get("data") if isinstance(event.get("data"), dict) else {}
    resend_id = str(data.get("email_id") or "")[:128] or None
    bounce = data.get("bounce") if isinstance(data.get("bounce"), dict) else {}
    summary = json.dumps({k: v for k, v in {
        "bounce_type": bounce.get("type"), "bounce_sub_type": bounce.get("subType"),
        "tags": data.get("tags"),
    }.items() if v}, ensure_ascii=False)[:500]
    recipients = [str(item).strip().lower() for item in (data.get("to") or [])
                  if isinstance(item, str)]
    async with pool.connection() as conn, conn.transaction():
        cursor = await conn.execute(
            """INSERT INTO quest_mail_events (svix_id, resend_id, type, payload_summary)
               VALUES (%s, %s, %s, %s) ON CONFLICT (svix_id) DO NOTHING RETURNING id""",
            (request.headers.get("svix-id"), resend_id, kind, summary),
        )
        fresh = await cursor.fetchone() is not None
        reason = SUPPRESSING_EVENTS.get(kind)
        if fresh and reason and (reason == "complained" or hard_bounce(data)):
            await conn.execute(
                """UPDATE quest_participants
                   SET mail_suppressed_at = coalesce(mail_suppressed_at, now()),
                       mail_suppressed_reason = coalesce(mail_suppressed_reason, %s)
                   WHERE id IN (SELECT participant_id FROM quest_mail_log
                                WHERE resend_id = %s)
                      OR email = ANY(%s)""",
                (reason, resend_id, recipients),
            )
    return {"success": True}


# --- admin ------------------------------------------------------------------

AdminKey = Annotated[str, Depends(verify_admin_key)]


@router.get("/admin/quest/mail/overview")
async def mail_overview(_admin: AdminKey, pool=Depends(get_db_pool)):
    async with pool.connection() as conn:
        return await quest_mailer.overview(PgMailStore(conn), Settings.from_env())


@router.put("/admin/quest/mail/mode")
async def set_mail_mode(payload: ModeUpdate, _admin: AdminKey, pool=Depends(get_db_pool)):
    async with pool.connection() as conn:
        await PgMailStore(conn).set_mode(payload.mode)
    return {"mode": payload.mode}


@router.get("/admin/quest/mail/preview")
async def mail_preview(
    _admin: AdminKey,
    key: Annotated[str, Query(min_length=1, max_length=40)],
    segment: Annotated[str | None, Query(max_length=40)] = None,
):
    try:
        segment, mail = quest_mailer.sample_mail(key, segment, Settings.from_env())
    except KeyError as error:
        raise HTTPException(404, "Unbekannte Mail oder unbekanntes Segment.") from error
    return {"key": key, "segment": segment, **mail}


@router.post("/admin/quest/mail/test")
async def mail_test(payload: TestMailRequest, _admin: AdminKey):
    settings = Settings.from_env()
    if not settings.api_key:
        raise HTTPException(503, "RESEND_API_KEY ist nicht gesetzt.")
    try:
        return await quest_mailer.send_test(settings, payload.key, payload.to,
                                            payload.segment)
    except KeyError as error:
        raise HTTPException(404, "Unbekannte Mail oder unbekanntes Segment.") from error
    except ResendError as error:
        raise HTTPException(502, f"Versand fehlgeschlagen: {error}") from error


@router.get("/admin/quest/referrals")
async def referrals(_admin: AdminKey, pool=Depends(get_db_pool)):
    async with pool.connection() as conn:
        cursor = await conn.execute(
            """SELECT p.email, p.referral_code, count(r.id) AS referred_count
               FROM quest_participants p
               LEFT JOIN quest_participants r ON r.referred_by = p.id
               WHERE NOT p.is_preview
               GROUP BY p.id, p.email, p.referral_code
               ORDER BY referred_count DESC, p.email"""
        )
        rows = await cursor.fetchall()
    return [dict(row) for row in rows]
