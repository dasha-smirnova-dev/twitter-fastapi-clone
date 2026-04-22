from pydantic import BaseModel, ConfigDict, Field


class LikeSchema(BaseModel):
    user_id: int
    name: str

    model_config = ConfigDict(from_attributes=True)


class SimpleUserSchema(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)


class UserSchema(SimpleUserSchema):
    id: int
    name: str = Field(alias="username")

    model_config = ConfigDict(from_attributes=True)


class UserResponse(BaseModel):
    result: bool
    user: UserSchema
