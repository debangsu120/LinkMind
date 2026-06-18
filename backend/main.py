from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List
import logging

import config
from llm_engine import llm_engine
from linkedin_client import linkedin_client
from database import database

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=config.Config.APP_NAME,
    version=config.Config.VERSION,
    description="AI-Powered LinkedIn Post Generator with llama.cpp"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GeneratePostRequest(BaseModel):
    topic: str
    style: str


class LinkedInCredentialsRequest(BaseModel):
    client_id: str
    client_secret: str


class LinkedInAuthRequest(BaseModel):
    code: str


class PostTextRequest(BaseModel):
    text: str


@app.get("/")
async def root():
    return {
        "name": config.Config.APP_NAME,
        "version": config.Config.VERSION,
        "status": "running"
    }


@app.get("/api/models/status")
async def models_status():
    return llm_engine.get_models_status()


@app.get("/api/post/styles")
async def get_styles():
    return {
        "styles": list(config.Config.POST_STYLES.items())
    }


@app.post("/api/generate")
async def generate_post(request: GeneratePostRequest):
    try:
        logger.info(f"Generating post: {request.topic[:50]}... style: {request.style}")
        
        result = llm_engine.generate_post(request.topic, request.style)
        
        post_id = database.save_post(
            topic=request.topic,
            style=request.style,
            content=result["text"]
        )
        
        callback_summary = llm_engine.callback_validate(result["text"])
        
        return {
            "success": True,
            "post_id": post_id,
            "content": result["text"],
            "model": result["model"],
            "elapsed_seconds": result["elapsed_seconds"],
            "callback_summary": callback_summary
        }
    
    except Exception as e:
        logger.error(f"Generation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/history")
async def get_history(limit: int = 20):
    posts = database.get_history(limit)
    return {"posts": posts}


@app.get("/api/stats")
async def get_stats():
    return database.get_stats()


@app.post("/api/linkedin/credentials")
async def save_linkedin_credentials(req: LinkedInCredentialsRequest):
    try:
        linkedin_client.save_app_credentials(req.client_id, req.client_secret)
        return {"success": True, "message": "Credentials saved"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/linkedin/auth/url")
async def get_linkedin_auth_url():
    creds = linkedin_client.load_app_credentials()
    if not creds:
        raise HTTPException(status_code=400, detail="No credentials configured")
    
    result = linkedin_client.get_auth_url(creds["client_id"])
    return result


@app.post("/api/linkedin/auth/callback")
async def linkedin_auth_callback(req: LinkedInAuthRequest):
    creds = linkedin_client.load_app_credentials()
    if not creds:
        raise HTTPException(status_code=400, detail="No credentials configured")
    
    result = linkedin_client.exchange_code_for_token(
        req.code,
        creds["client_id"],
        creds["client_secret"]
    )
    
    if result:
        return {
            "success": True,
            "profile": {
                "first_name": result["profile"].get("localizedFirstName"),
                "last_name": result["profile"].get("localizedLastName")
            }
        }
    else:
        raise HTTPException(status_code=400, detail="Authentication failed")


@app.get("/api/linkedin/profile")
async def get_linkedin_profile():
    if not linkedin_client.is_authenticated():
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    profile = linkedin_client.get_profile()
    if profile:
        return {
            "first_name": profile.get("localizedFirstName"),
            "last_name": profile.get("localizedLastName"),
            "profile_url": profile.get("vanityName")
        }
    raise HTTPException(status_code=404, detail="Profile not found")


@app.post("/api/linkedin/post")
async def post_to_linkedin(req: PostTextRequest):
    if not linkedin_client.is_authenticated():
        raise HTTPException(status_code=401, detail="Not authenticated with LinkedIn")
    
    result = linkedin_client.create_post(req.text)
    
    if result:
        linkedin_id = result.get("id", "unknown")
        return {
            "success": True,
            "linkedin_id": linkedin_id,
            "message": "Posted successfully!"
        }
    else:
        raise HTTPException(status_code=500, detail="Failed to post to LinkedIn")


@app.post("/api/linkedin/logout")
async def logout_linkedin():
    linkedin_client.logout()
    return {"success": True, "message": "Logged out"}


@app.get("/api/linkedin/status")
async def linkedin_status():
    return {
        "authenticated": linkedin_client.is_authenticated()
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)