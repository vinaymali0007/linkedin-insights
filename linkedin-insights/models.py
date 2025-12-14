from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Page(Base):
    __tablename__ = "pages"

    id = Column(Integer, primary_key=True, index=True)
    linkedin_id = Column(String(50), unique=True, index=True) 
    name = Column(String(255), index=True)
    description = Column(Text)
    website = Column(String(512), nullable=True) 
    industry = Column(String(255), index=True)
    followers_count = Column(Integer, default=0, index=True)
    head_count = Column(Integer, default=0)
    specialties = Column(String(512), nullable=True) 
    profile_pic_url = Column(String(1024), nullable=True) 
    
    posts = relationship("Post", back_populates="page", cascade="all, delete-orphan")
    employees = relationship("SocialMediaUser", back_populates="page", cascade="all, delete-orphan")

class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text)
    media_url = Column(String(1024), nullable=True) 
    likes_count = Column(Integer, default=0)
    page_id = Column(Integer, ForeignKey("pages.id"))

    page = relationship("Page", back_populates="posts")
    comments = relationship("Comment", back_populates="post", cascade="all, delete-orphan")

class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text)
    author_name = Column(String(255)) 
    post_id = Column(Integer, ForeignKey("posts.id"))

    post = relationship("Post", back_populates="comments")

class SocialMediaUser(Base):
    __tablename__ = "social_users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255)) 
    profile_url = Column(String(1024), nullable=True) 
    role = Column(String(255), nullable=True) 
    page_id = Column(Integer, ForeignKey("pages.id")) 

    page = relationship("Page", back_populates="employees")