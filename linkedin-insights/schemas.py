from pydantic import BaseModel, ConfigDict
from typing import List, Optional

# --- Base Models ---
class CommentBase(BaseModel):
    content: str
    author_name: str

class PostBase(BaseModel):
    content: str
    media_url: Optional[str] = None
    likes_count: int = 0

class EmployeeBase(BaseModel):
    name: str
    profile_url: Optional[str] = None
    role: Optional[str] = None

class PageBase(BaseModel):
    name: str
    linkedin_id: str
    description: Optional[str] = None
    website: Optional[str] = None
    industry: Optional[str] = None
    followers_count: int = 0
    head_count: int = 0
    specialties: Optional[str] = None
    profile_pic_url: Optional[str] = None

# --- Create Models (Nested for Scraper Output) ---
class CommentCreate(CommentBase):
    pass

class PostCreate(PostBase):
    comments: List[CommentCreate] = []

class EmployeeCreate(EmployeeBase):
    pass

class PageCreate(PageBase):
    # The scraper will return a Page with a list of posts and employees
    posts: List[PostCreate] = []
    employees: List[EmployeeCreate] = []

# --- Response Models (Flat or Nested as needed) ---
class CommentResponse(CommentBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class PostResponse(PostBase):
    id: int
    comments: List[CommentResponse] = []
    model_config = ConfigDict(from_attributes=True)

class EmployeeResponse(EmployeeBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class PageResponse(PageBase):
    id: int
    posts: List[PostResponse] = []
    employees: List[EmployeeResponse] = []
    model_config = ConfigDict(from_attributes=True)