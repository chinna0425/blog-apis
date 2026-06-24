from pydantic import BaseModel

#Input Schema
class BlogCreate(BaseModel):
    title:str
    content:str

class BlogResponse(BaseModel):
    id:int
    title:str
    content:str

    class Config: # it is used for automatic conversion of db object to pydantic dict
        from_attributes=True