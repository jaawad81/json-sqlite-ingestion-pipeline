from pydantic import BaseModel,ValidationError,field_validator
from typing import Any
from .validate_appointment import Appointment

class FlagAppointment(BaseModel):
    flag:bool
    reason:str | None= None
    appointment: Appointment | None
    raw_data:dict[str,Any] | None= None


    @classmethod
    def flag_appointment(cls,data:dict[str,Any])->FlagAppointment:
        try:
            appt=Appointment.model_validate(data)
        except ValidationError as exc:
            reasons=[
                 f" {'.'.join(str(part) for part in err['loc'])}: {err['msg']}"
                     for err in exc.errors()
            ]
            return cls(
                flag=True,
                reason="; ".join(reasons),
                raw_data=data,
                appointment=None
            )
        return cls(
                    flag=False,
                    reason=None,
                    appointment=appt,
                    raw_data=None                    
                    )


