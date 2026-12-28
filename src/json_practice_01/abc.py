from pydantic import BaseModel,Field,ValidationError


class abc(BaseModel):
    a:int =Field(gt=0)
    b:str=Field(min_length=4)
    c:df

class df(BaseModel):
    d:bool
    e:de

class de(BaseModel):
    f:int = Field(gt=10)
try:
    z=abc.model_validate({"a":"1","b":"dd22","c":{"d":"dkdj","e":3}})
except ValidationError as exc:
    for err in exc.errors(include_input=False):
        print(".".join(str(e) for e in err["loc"]),"||",err["msg"])
        print("----------------")