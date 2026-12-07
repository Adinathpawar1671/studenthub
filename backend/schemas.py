from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict, field_validator, model_validator
from urllib.parse import urlsplit
from datetime import timezone
import re

def validate_attachment(value):
    if value is None or value == "":
        return None
    if re.fullmatch(r"/static/uploads/[a-f0-9]{32}\.(pdf|png|jpg|jpeg)", value):
        return value
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Attachment must be an HTTPS URL or a local uploaded file")
    return value

def normalize_expiry(value):
    if value is not None and value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value
from backend.models import UserRole, SpaceType, NoticeCategory

# --- Auth Schemas ---
class Token(BaseModel):
    access_token: Optional[str] = None
    token_type: str = "bearer"
    role: UserRole
    username: str
    space_id: Optional[int] = None

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[UserRole] = None
    space_id: Optional[int] = None

class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=72)

# --- Space Schemas ---
class SpaceBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    description: str
    college: str = "Main Campus"
    type: SpaceType = SpaceType.DEPARTMENT

class SpaceCreate(SpaceBase):
    manager_username: Optional[str] = None  # If admin wants to assign an existing manager or create new

class SpaceUpdate(BaseModel):
    @model_validator(mode="after")
    def reject_null_required(self):
        for key in ['name', 'description', 'college', 'type', 'is_active']:
            if key in self.model_fields_set and getattr(self,key) is None:
                raise ValueError(f"{key} cannot be null")
        return self
    name: Optional[str] = None
    description: Optional[str] = None
    college: Optional[str] = None
    type: Optional[SpaceType] = None
    is_active: Optional[bool] = None

class SpaceResponse(SpaceBase):
    id: int
    is_active: bool
    created_at: datetime
    manager_name: Optional[str] = None
    manager_username: Optional[str] = None
    manager_email: Optional[str] = None
    manager_office: Optional[str] = None
    manager_bio: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

# --- User Schemas ---
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    role: UserRole = UserRole.SPACE_MANAGER
    space_id: Optional[int] = None
    full_name: Optional[str] = None
    email: Optional[str] = None
    office_location: Optional[str] = None
    bio: Optional[str] = None

class UserCreate(UserBase):
    password: Optional[str] = None  # If none, auto-generated

class UserUpdate(BaseModel):
    @model_validator(mode="after")
    def reject_null_required(self):
        for key in ['is_active']:
            if key in self.model_fields_set and getattr(self,key) is None:
                raise ValueError(f"{key} cannot be null")
        return self
    is_active: Optional[bool] = None
    space_id: Optional[int] = None
    full_name: Optional[str] = None
    email: Optional[str] = None
    office_location: Optional[str] = None
    bio: Optional[str] = None

class UserResponse(UserBase):
    must_change_password: bool = False
    id: int
    is_active: bool
    created_at: datetime
    space: Optional[SpaceResponse] = None

    model_config = ConfigDict(from_attributes=True)

class ManagerCredentialResponse(BaseModel):
    user: UserResponse
    temporary_password: str

class ManagerDirectoryItem(BaseModel):
    space_id: int
    space_name: str
    space_type: SpaceType
    space_description: str
    college: str = "Main Campus University"
    manager_name: str
    manager_username: str
    email: str
    office_location: Optional[str] = None
    bio: Optional[str] = None
    notices_count: int = 0

# --- Notice Schemas ---
class NoticeBase(BaseModel):
    _attachment = field_validator("attachment_url")(validate_attachment)
    _expiry = field_validator("expires_at")(normalize_expiry)
    title: str = Field(..., min_length=3, max_length=200)
    description: str
    category: NoticeCategory = NoticeCategory.GENERAL
    is_important: bool = False
    attachment_url: Optional[str] = None
    expires_at: Optional[datetime] = None

class NoticeCreate(NoticeBase):
    space_id: Optional[int] = None

class NoticeUpdate(BaseModel):
    @model_validator(mode="after")
    def reject_null_required(self):
        for key in ['title', 'description', 'category', 'is_important', 'is_hidden']:
            if key in self.model_fields_set and getattr(self,key) is None:
                raise ValueError(f"{key} cannot be null")
        return self
    _attachment = field_validator("attachment_url")(validate_attachment)
    _expiry = field_validator("expires_at")(normalize_expiry)
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[NoticeCategory] = None
    is_important: Optional[bool] = None
    attachment_url: Optional[str] = None
    expires_at: Optional[datetime] = None
    is_hidden: Optional[bool] = None

class NoticeResponse(BaseModel):
    title: str
    description: str
    category: NoticeCategory
    is_important: bool
    attachment_url: Optional[str] = None
    expires_at: Optional[datetime] = None
    id: int
    space_id: int
    author_id: int
    is_hidden: bool
    created_at: datetime
    updated_at: datetime
    space_name: Optional[str] = None
    space_type: Optional[SpaceType] = None
    is_expired: bool = False

    model_config = ConfigDict(from_attributes=True)
