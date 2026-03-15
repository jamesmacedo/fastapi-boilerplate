from sqlalchemy import text

from app.core.controller import Controller, Get
from app.core.database import DbSession


@Controller("/health", tags=["health"])
class HealthController:
    def __init__(self, db: DbSession):
        self.db = db

    @Get()
    def check(self) -> dict[str, str]:
        self.db.execute(text("SELECT 1"))
        return {"status": "ok"}
