"""Registrations for the HackTheRied hackathon (18.–19. February 2027, KAMÜ Bürstadt)."""

from typing import Annotated, Literal

from dependencies import get_db_pool, verify_admin_key
from endpoints.quest import LOCK_CLASS, email_value, rate_limited, window_wait
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator, model_validator

router = APIRouter(tags=["Hackathon"])
NEWSLETTER_CONSENT_VERSION = "hackathon-2027-v1"
# New registrations per hour, counted in the database across all API workers
# (nginx only sees the Vercel servers, so its per-IP limit cannot tell people apart).
NEW_REGISTRATION_LIMIT = 100
NEW_REGISTRATION_LOCK = 2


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
    team_status: Literal["has_team", "looking", "solo"] | None = None
    team_name: str | None = Field(default=None, max_length=100)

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

    @field_validator("school", "diet", "team_name")
    @classmethod
    def blank_is_none(cls, value: str | None) -> str | None:
        return optional_text(value)

    @model_validator(mode="after")
    def team_name_only_with_team(self):
        # A team name only means something for people who already have a team.
        if self.team_status != "has_team":
            self.team_name = None
        return self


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
        cursor = await conn.execute(
            "SELECT 1 FROM hackathon_registrations WHERE email = %s FOR UPDATE",
            (payload.email,),
        )
        if await cursor.fetchone() is None:
            # Updates of an existing registration are not limited.
            await conn.execute("SELECT pg_advisory_xact_lock(%s, %s)",
                               (LOCK_CLASS, NEW_REGISTRATION_LOCK))
            waiting = await window_wait(conn, "hackathon_registrations", "created_at",
                                        NEW_REGISTRATION_LIMIT)
            if waiting is not None:
                return rate_limited("Gerade kommen sehr viele Anmeldungen auf einmal an.",
                                    waiting)
        await conn.execute(
            """INSERT INTO hackathon_registrations
                   (email, name, age, school, diet, days, parent_consent,
                    team_status, team_name)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
               ON CONFLICT (email) DO UPDATE SET
                   name = EXCLUDED.name,
                   age = EXCLUDED.age,
                   school = EXCLUDED.school,
                   diet = EXCLUDED.diet,
                   days = EXCLUDED.days,
                   parent_consent = EXCLUDED.parent_consent,
                   team_status = EXCLUDED.team_status,
                   team_name = EXCLUDED.team_name,
                   updated_at = now()""",
            (payload.email, payload.name, payload.age, payload.school, payload.diet,
             payload.days, payload.parent_consent, payload.team_status, payload.team_name),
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
                      team_status, team_name, created_at, updated_at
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
