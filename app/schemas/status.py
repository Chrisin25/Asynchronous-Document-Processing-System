from uuid import UUID

from pydantic import BaseModel


class StatusResponse(BaseModel):
    job_id: UUID
    filename: str
    status: str
    extracted_text: str | None