# "clinical_information": {
#         "referral_required": true,
#         "referral_date": "2026-10-15",
#         "priority": "Routine"
#       },

from pydantic import BaseModel,field_validator,model_validator,ConfigDict
from enum import StrEnum
from datetime import datetime,date,timezone
from typing import Any

class Priority(StrEnum):
    ROUTINE="routine"
    URGENT="urgent"
    ASAP="asap"
    STAT="stat" 


class ClinincalInformation(BaseModel):
   
    referral_required:bool
    referral_date:date | None= None
    priority:Priority

    @field_validator("priority", mode="before")
    @classmethod
    def validate_priority(cls,value)->str:
        return value.strip().lower()
    @model_validator(mode="after")
    def validate_referal(self)->ClinincalInformation:
        today_dt=datetime.now(timezone.utc).date()
        if self.referral_required:
            if not self.referral_date:
                raise ValueError(f"referral date is mandatory in case of referral reuqire {self.referral_required}")
            elif self.referral_date>today_dt:
                raise ValueError(f"{self.referral_date} must be in the past")
        else:
            if self.referral_date  is not None:
                raise ValueError("'refferal' is not required when refferal_required is fale")
        return self 

    def to_row_clinical_information(self)->dict[str,Any]:
        return {
            "referral_required":self.referral_required,
            "referral_date":self.referral_date,
            "priority":self.priority
        }