import ijson
from collections.abc import Iterator
from ijson.common import JSONError
from json import JSONDecodeError
from pathlib import Path
from typing import Any
from json_practice_01.config import DATA_FILE_PATH

def is_file_exists(file_path:Path=DATA_FILE_PATH)->bool:
    try:
        if file_path.exists():
         return True
    except FileExistsError:
        raise ("file does not exists")
    
def is_valid_json(file_path=DATA_FILE_PATH)-> bool :
    try:
        with open(file_path,'rb') as file:
            parser=ijson.parse(file)
            for _ in parser:
                pass
            return True
    except JSONDecodeError as e:
        raise("JSON DECOGING ERROR",e)
    except JSONError as jse:
      raise ("JSON ERROR:",jse)
    except UnicodeDecodeError as ude:
      raise ("JSON UNICODE ERROR:",ude)   
    except OSError as ose:
      raise ("OS Error:",ose)

    
def load_json(file_path:Path=DATA_FILE_PATH)->dict:
    if not is_file_exists(file_path):
         print("file does not exists")
    if not is_valid_json(file_path):
        print("file is not valid")
    try:
        metadata_payload=load_metadata()
        appointment=load_appointment()
        # return appointment
        return appointment
    except JSONDecodeError as e:
        raise('JSON Invalid error:',e)


def load_metadata(file_path:Path=DATA_FILE_PATH)->dict[str,Any]:
    with open(file_path,'rb') as file:
        metadata=next(ijson.items(file,"metadata"),None)
    if metadata is None:
        raise ValueError("Missing 'metadata' object in json")
    return metadata

def load_appointment(file_path:Path=DATA_FILE_PATH)->Iterator[dict[str, Any]]:
    with open(file_path,'rb') as file:
        appointments=ijson.items(file,"appointments.item")
        try:
            appointment=next(appointments)
        except StopIteration as exc:
            raise ValueError("Missing or Empty appointments Array") from exc
        yield appointment 
        yield from appointments



    