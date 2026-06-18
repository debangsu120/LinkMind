import os
import json
import logging
import time
import hashlib
from pathlib import Path
from typing import Optional, Dict
from cryptography.fernet import Fernet

import requests
import config as cfg

logger = logging.getLogger(__name__)


class LinkedInClient:
    def __init__(self):
        self.base_dir = Path(__file__).parent.parent
        self.credentials_file = self.base_dir / "data" / "linkedin_credentials.enc"
        self._fernet = self._get_fernet()
        self.access_token: Optional[str] = None
        self.person_urn: Optional[str] = None
        self._load_saved_token()
    
    def _get_fernet(self) -> Fernet:
        key_file = self.base_dir / ".key"
        if key_file.exists():
            key = key_file.read_bytes()
        else:
            key = Fernet.generate_key()
            key_file.write_bytes(key)
        return Fernet(key)
    
    def _load_saved_token(self):
        token_file = self.base_dir / "data" / "linkedin_token.json"
        if token_file.exists():
            try:
                data = json.loads(token_file.read_text())
                self.access_token = data.get("access_token")
                self.person_urn = data.get("person_urn")
            except Exception:
                pass
    
    def save_token(self, access_token: str, person_urn: str):
        self.access_token = access_token
        self.person_urn = person_urn
        
        token_file = self.base_dir / "data" / "linkedin_token.json"
        token_file.parent.mkdir(exist_ok=True)
        token_file.write_text(json.dumps({
            "access_token": access_token,
            "person_urn": person_urn
        }))
    
    def save_app_credentials(self, client_id: str, client_secret: str):
        creds = {"client_id": client_id, "client_secret": client_secret}
        self.credentials_file.parent.mkdir(exist_ok=True)
        encrypted = self._fernet.encrypt(json.dumps(creds).encode())
        self.credentials_file.write_bytes(encrypted)
    
    def load_app_credentials(self) -> Optional[Dict]:
        if not self.credentials_file.exists():
            return None
        try:
            encrypted = self.credentials_file.read_bytes()
            decrypted = self._fernet.decrypt(encrypted)
            return json.loads(decrypted)
        except Exception:
            return None
    
    def get_auth_url(self, client_id: str) -> dict:
        state = hashlib.sha256(str(time.time()).encode()).hexdigest()
        
        auth_url = (
            f"https://www.linkedin.com/oauth/v2/authorization?"
            f"response_type=code&"
            f"client_id={client_id}&"
            f"redirect_uri={cfg.LINKEDIN_REDIRECT_URI}&"
            f"scope={cfg.LINKEDIN_SCOPE.replace(' ', '%20')}&"
            f"state={state}"
        )
        
        return {
            "url": auth_url,
            "state": state
        }
    
    def exchange_code_for_token(self, code: str, client_id: str, client_secret: str) -> Optional[dict]:
        url = "https://www.linkedin.com/oauth/v2/accessToken"
        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": Config.LINKEDIN_REDIRECT_URI,
            "client_id": client_id,
            "client_secret": client_secret
        }
        
        try:
            response = requests.post(url, data=data, timeout=30)
            if response.status_code == 200:
                token_data = response.json()
                access_token = token_data.get("access_token")
                
                profile = self._get_profile(access_token)
                if profile:
                    person_urn = profile.get("id")
                    self.save_token(access_token, person_urn)
                    return {
                        "access_token": access_token,
                        "person_urn": person_urn,
                        "profile": profile
                    }
            else:
                logger.error(f"Token exchange failed: {response.text}")
                return None
        except Exception as e:
            logger.error(f"Token exchange error: {e}")
            return None
    
    def _get_profile(self, token: str) -> Optional[Dict]:
        url = "https://api.linkedin.com/v2/me"
        headers = {"Authorization": f"Bearer {token}"}
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            if response.status_code == 200:
                return response.json()
            return None
        except Exception:
            return None
    
    def get_profile(self) -> Optional[Dict]:
        if not self.access_token:
            return None
        
        profile = self._get_profile(self.access_token)
        if profile:
            self.person_urn = profile.get("id")
        return profile
    
    def create_post(self, text: str) -> Optional[Dict]:
        if not self.access_token or not self.person_urn:
            return None
        
        url = "https://api.linkedin.com/v2/ugcPosts"
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0"
        }
        
        author = f"urn:li:person:{self.person_urn}"
        
        payload = {
            "author": author,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {
                        "text": text
                    },
                    "shareMediaCategory": "NONE"
                }
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
            }
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            if response.status_code == 201:
                logger.info("Post created successfully!")
                return response.json()
            else:
                logger.error(f"Post creation failed: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            logger.error(f"Post error: {e}")
            return None
    
    def is_authenticated(self) -> bool:
        return self.access_token is not None and self.person_urn is not None
    
    def logout(self):
        self.access_token = None
        self.person_urn = None
        
        token_file = self.base_dir / "data" / "linkedin_token.json"
        if token_file.exists():
            token_file.unlink()


linkedin_client = LinkedInClient()