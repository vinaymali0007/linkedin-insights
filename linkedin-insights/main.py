from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import models, schemas, crud, database, scraper_service

# Init DB (Remember: Use Alembic for prod)
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="LinkedIn Insights Microservice")

@app.get("/page/{linkedin_id}", response_model=schemas.PageResponse)
def get_page_insights(
    linkedin_id: str,
    db: Session = Depends(database.get_db)
):
    # 1. Check DB
    db_page = crud.get_page_by_linkedin_id(db, linkedin_id=linkedin_id)
    if db_page:
        return db_page
    
    # 2. Scrape (Strict)
    print(f"[*] Page {linkedin_id} not found in DB. Scraping...")
    try:
        scraped_data = scraper_service.scrape_linkedin_page(linkedin_id)
    except Exception as e:
        error_msg = str(e)
        if "Auth Wall" in error_msg:
            raise HTTPException(status_code=403, detail="LinkedIn blocked the request (Auth Wall). Try again later or use an authenticated session.")
        else:
            raise HTTPException(status_code=404, detail=f"Scraping failed: {error_msg}")
    
    # 3. Store in DB
    new_page = crud.create_full_page_data(db, scraped_data)
    return new_page

@app.get("/search/", response_model=List[schemas.PageResponse])
def search_pages(
    min_followers: Optional[int] = Query(None, description="Minimum follower count"),
    max_followers: Optional[int] = Query(None, description="Maximum follower count"),
    industry: Optional[str] = Query(None, description="Industry filter (e.g., Tech)"),
    name_search: Optional[str] = Query(None, description="Partial name match"),
    db: Session = Depends(database.get_db)
):
    """
    Mandatory Req 3.1: Find by follower range, name, industry.
    """
    results = crud.get_pages_filtered(
        db, 
        min_followers=min_followers, 
        max_followers=max_followers, 
        industry=industry, 
        name_search=name_search
    )
    return results