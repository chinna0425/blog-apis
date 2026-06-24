from fastapi import FastAPI,Depends,HTTPException,Response, status
from sqlalchemy.orm import Session
from database import engine,SessionLocal
import models
import schemas
from auth import create_token,verify_token

models.Base.metadata.create_all(bind=engine)

app=FastAPI()

#DB Dependency

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

#Login API

@app.post("/login")
def login():
    return {
        "access_token":create_token({"user":"admin"}),
        "token_type":"bearer"
    }


#Home route
@app.get("/")
def home():
    return {
        "message":"Blog Api started"
    }

# Create Blog (Protected)
@app.post("/blogs",response_model=schemas.BlogResponse)
def create_blog(blog:schemas.BlogCreate,db:Session=Depends(get_db),user=Depends(verify_token)):
    new_blog=models.Blog(title=blog.title,content=blog.content)
    db.add(new_blog)
    db.commit()
    db.refresh(new_blog)
    return new_blog

# Read All Blogs

@app.get("/blogs", response_model=list[schemas.BlogResponse])
def get_blogs(
    search: str = "",
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    
    blogs = (
        db.query(models.Blog)
        .filter(models.Blog.title.contains(search))
        .offset(skip)
        .limit(limit)
        .all()
    )

    return blogs

# Read One Blog

@app.get("/blogs/{id}",response_model=schemas.BlogResponse)
def get_blog(id:int,db:Session=Depends(get_db)):
    blog=db.query(models.Blog).filter(models.Blog.id==id).first()
    if not blog:
        raise HTTPException(status_code=404,detail="Blog not found")
    return blog

#Update Blog
@app.put("/blogs/{id}",response_model=schemas.BlogResponse)
def  update_blog(id:int,blog:schemas.BlogCreate,db:Session=Depends(get_db),user=Depends(verify_token)):
    existingBlog=db.query(models.Blog).filter(models.Blog.id==id).first()
    if not existingBlog:
        raise HTTPException(status_code=404,detail="Blog not found")
    if blog.title:
        existingBlog.title=blog.title
    if blog.content:
        existingBlog.content=blog.content
    
    db.commit()
    return existingBlog

# Delete Blog

@app.delete("/blogs/{id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_blog(id:int,db:Session=Depends(get_db),user=Depends(verify_token)):
    existingBlog=db.query(models.Blog).filter(models.Blog.id==id)
    if not existingBlog.first():
        raise HTTPException(status_code=404,detail="Blog not found")
    existingBlog.delete(synchronize_session=False)
    db.commit()
    