from sqlalchemy.orm import Session
from sqlalchemy import and_
import models, schemas

# --- Write Operations ---
def create_full_page_data(db: Session, page_data: schemas.PageCreate):
    """
    Saves Page, Posts, Comments, and Employees in one transaction.
    """
    # 1. Create Page
    db_page = models.Page(
        name=page_data.name,
        linkedin_id=page_data.linkedin_id,
        description=page_data.description,
        website=page_data.website,
        industry=page_data.industry,
        followers_count=page_data.followers_count,
        head_count=page_data.head_count,
        specialties=page_data.specialties,
        profile_pic_url=page_data.profile_pic_url
    )
    db.add(db_page)
    db.commit()
    db.refresh(db_page)

    # 2. Add Posts & Comments
    for post in page_data.posts:
        db_post = models.Post(
            content=post.content,
            media_url=post.media_url,
            likes_count=post.likes_count,
            page_id=db_page.id
        )
        db.add(db_post)
        db.commit()
        db.refresh(db_post)
        
        for comment in post.comments:
            db_comment = models.Comment(
                content=comment.content,
                author_name=comment.author_name,
                post_id=db_post.id
            )
            db.add(db_comment)
    
    # 3. Add Employees
    for emp in page_data.employees:
        db_emp = models.SocialMediaUser(
            name=emp.name,
            profile_url=emp.profile_url,
            role=emp.role,
            page_id=db_page.id
        )
        db.add(db_emp)
        
    db.commit()
    db.refresh(db_page)
    return db_page

# --- Read Operations (Filters) ---
def get_page_by_linkedin_id(db: Session, linkedin_id: str):
    return db.query(models.Page).filter(models.Page.linkedin_id == linkedin_id).first()

def get_pages_filtered(
    db: Session, 
    min_followers: int = None, 
    max_followers: int = None, 
    industry: str = None, 
    name_search: str = None
):
    query = db.query(models.Page)

    if min_followers is not None:
        query = query.filter(models.Page.followers_count >= min_followers)
    if max_followers is not None:
        query = query.filter(models.Page.followers_count <= max_followers)
    if industry:
        # Case-insensitive match
        query = query.filter(models.Page.industry.ilike(f"%{industry}%"))
    if name_search:
        # Case-insensitive substring match
        query = query.filter(models.Page.name.ilike(f"%{name_search}%"))
        
    return query.all()