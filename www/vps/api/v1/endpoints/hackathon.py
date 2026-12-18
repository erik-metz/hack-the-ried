"""Registrations for the HackTheRied hackathon (18.–19. February 2027, KAMÜ Bürstadt)."""

from typing import Annotated, Literal

from dependencies import get_db_pool, verify_admin_key
from endpoints.quest import email_value
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator

router = APIRouter(tags=["Hackathon"])
NEWSLETTER_CONSENT_VERSION = "hackathon-2027-v1"


def optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    value = value.strip()
    return value or None


class HackathonRegistration(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    name: str = Field(min_length=1, max_length=100)
    age: int = Field(ge=8, le=99)
    school: str | None = Field(default=None, max_length=150)
    diet: str | None = Field(default=None, max_length=300)
    days: Literal["18", "19", "both"]
    parent_consent: bool = False
    consent: bool

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return email_value(value)

    @field_validator("name")
    @classmethod
    def require_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Bitte gib deinen Namen ein.")
        return value

    @field_validator("school", "diet")
    @classmethod
    def blank_is_none(cls, value: str | None) -> str | None:
        return optional_text(value)


class RegistrationRemoval(BaseModel):
    email: str = Field(min_length=3, max_length=254)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return email_value(value)


@router.post("/hackathon/registrations", status_code=201)
async def register(payload: HackathonRegistration, pool=Depends(get_db_pool)):
    if not payload.consent:
        raise HTTPException(400, "Bitte bestätige die Einwilligung zur Anmeldung.")
    if payload.age < 18 and not payload.parent_consent:
        raise HTTPException(400, "Wenn du unter 18 bist, brauchen wir das Einverständnis "
                                 "deiner Eltern. Bitte setze das entsprechende Häkchen.")
    async with pool.connection() as conn, conn.transaction():
        await conn.execute(
            """INSERT INTO hackathon_registrations
                   (email, name, age, school, diet, days, parent_consent)
               VALUES (%s, %s, %s, %s, %s, %s, %s)
               ON CONFLICT (email) DO UPDATE SET
                   name = EXCLUDED.name,
                   age = EXCLUDED.age,
                   school = EXCLUDED.school,
                   diet = EXCLUDED.diet,
                   days = EXCLUDED.days,
                   parent_consent = EXCLUDED.parent_consent,
                   updated_at = now()""",
            (payload.email, payload.name, payload.age, payload.school, payload.diet,
             payload.days, payload.parent_consent),
        )
        await conn.execute(
            """INSERT INTO newsletter_subscribers (email, consent_text_version, category)
               VALUES (%s, %s, 'newsletter')
               ON CONFLICT (email, category) DO NOTHING""",
            (payload.email, NEWSLETTER_CONSENT_VERSION),
        )
    return {"success": True}


@router.get("/admin/hackathon/registrations")
async def list_registrations(
    _admin: Annotated[str, Depends(verify_admin_key)], pool=Depends(get_db_pool)
):
    async with pool.connection() as conn:
        cursor = await conn.execute(
            """SELECT email, name, age, school, diet, days, parent_consent,
                      created_at, updated_at
               FROM hackathon_registrations ORDER BY created_at"""
        )
        rows = await cursor.fetchall()
    return [dict(row) for row in rows]


@router.delete("/admin/hackathon/registrations")
async def remove_registration(
    payload: RegistrationRemoval,
    _admin: Annotated[str, Depends(verify_admin_key)],
    pool=Depends(get_db_pool),
):
    async with pool.connection() as conn:
        await conn.execute(
            "DELETE FROM hackathon_registrations WHERE email = %s", (payload.email,)
        )
    return {"success": True}
