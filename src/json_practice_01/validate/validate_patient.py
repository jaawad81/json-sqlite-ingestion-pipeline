#"patient": {
#         "patient_id": "PAT1001",
#         "date_of_birth": "1985-04-12",
#         "gender": "Female",
#         "postcode": "PO1 1AA"
#       },

from pydantic import BaseModel, Field,field_validator,StringConstraints,ConfigDict,model_validator
from typing import Any
from enum import StrEnum
from datetime import datetime,timezone
from typing import Annotated


class Gender(StrEnum):
    MALE="male"
    FEMALE="female"
    NOT_PREFER_TO_SAY="not prefer to say"
    OTHER="other"

_POSTCODE=r"^([Gg][Ii][Rr] 0[Aa]{2})|((([A-Za-z][0-9]{1,2})|(([A-Za-z][A-Ha-hJ-Yj-y][0-9]{1,2})|(([A-Za-z][0-9][A-Za-z])|([A-Za-z][A-Ha-hJ-Yj-y][0-9][A-Za-z]?))))\s?[0-9][A-Za-z]{2})$"
POSTCODE_VAL=Annotated[
        str,
            StringConstraints(
                strip_whitespace=True,
                to_upper=True,
                pattern=_POSTCODE
                )
            ]

class Patient(BaseModel):
    model_config=ConfigDict(
        str_strip_whitespace=True,
        populate_by_name=False,
        extra='forbid'
    )
    
    patient_id:str=Field(min_length=7, pattern=r"^(?i)PAT\d{4,5}$")
    date_of_birth:datetime
    gender:Gender
    postcode:POSTCODE_VAL

    @field_validator("gender",mode='before')
    @classmethod
    def validate_gender(cls,val:str)->str:
         return val.strip().lower() if isinstance(val,str) else val

    @field_validator("postcode",mode="before")
    @classmethod
    def validate_postcode(cls,val:object)->object:
        if isinstance(val,str) and not val.strip():
            raise  ValueError("postcode canot be empty")
        return val
    @field_validator("date_of_birth",mode="before")
    @classmethod
    def validate_dob(cls,val:object)->object:
        if isinstance(val,datetime):
            dob=val
        elif isinstance(val,str):
            try:
                dob=datetime.fromisoformat(val)
            except ValueError as exc:
                            raise ValueError(f"{val!r} is not valid iso format datetime") from exc
        else:
            raise ValueError(f"{val} is not valid datetime")
        if dob.tzinfo is None:
             dob=dob.replace(tzinfo=timezone.utc)
        else:
            dob=dob.astimezone(timezone.utc)        
        dt=datetime.now(timezone.utc)
        if dob<dt:
             return dob.date().isoformat()
        else:
             raise ValueError(f"{dob} is not valid")

    def to_row_patient(self)->dict[str,Any]:
         return (
              {
                   "patient_id":self.patient_id,
                   "date_of_birth":self.date_of_birth.date().isoformat(),
                   "gender":self.gender,
                   "postcode":self.postcode
              }
         )
    

    
    