from fastapi import APIRouter


router= APIRouter(prefix="/api/auth" , tags=["Authentication"])




@router.get("/")
def test():
    return {"Message" : "Welcome to our server"}