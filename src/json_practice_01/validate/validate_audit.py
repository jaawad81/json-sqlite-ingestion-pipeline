# "audit": {
#         "created_at": "2026-10-15T10:30:00Z",
#         "updated_at": "2026-12-20T10:00:00Z",
#         "record_version":1
#       }
from pydantic import BaseModel,ConfigDict,field_validator,Field,model_validator
from datetime import datetime,timezone


class Audit(BaseModel):
    created_at:datetime
    updated_at:datetime
    record_version:int=Field(ge=1)
    @model_validator(mode='after')
    def validate_dates(self)->Audit:
        created_at=(
            self.created_at.replace(tzinfo=timezone.utc)
            if self.created_at.tzinfo is None
            else self.created_at.astimezone(timezone.utc)
        )
        updated_at=(
                    self.updated_at.replace(tzinfo=timezone.utc)
                    if self.updated_at.tzinfo is None
                    else self.updated_at.astimezone(timezone.utc)
                )
        if created_at>updated_at:
              raise ValueError(
                f"updated_at ({updated_at.isoformat()}) cannot be earlier than "
                f"created_at ({created_at.isoformat()})."
            )
        self.created_at=created_at
        self.updated_at=updated_at
        return self
   
    def to_row_audit(self)->dict:
        return {
            "created_at":self.created_at,
            "updated_at":self.updated_at,
            "version":self.record_version
        }
        
        

