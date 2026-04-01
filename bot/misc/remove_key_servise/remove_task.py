from pydantic import BaseModel, Field


class TaskRemove(BaseModel):
    name_key: str = Field()
    server_id: int = Field()
