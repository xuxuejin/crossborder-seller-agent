from pydantic import BaseModel


class CaptchaOut(BaseModel):
    img: str
    uuid: str
