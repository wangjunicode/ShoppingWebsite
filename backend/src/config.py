"""Configuration management"""
import os
from pathlib import Path
from functools import lru_cache

import yaml
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    # App
    app_name: str = "Shopping Website"
    debug: bool = False
    
    # Server
    frontend_port: int = 3000
    backend_port: int = 3080
    nginx_port: int = 8081
    
    # Database
    database_path: str = "data/db/shop.db"
    
    # JWT
    jwt_secret_key: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_days: int = 7
    
    # Upload
    upload_max_size_mb: int = 5
    upload_allowed_types: list = ["image/jpeg", "image/png", "image/gif", "image/webp"]
    
    # Order
    payment_timeout_minutes: int = 30
    auto_confirm_days: int = 7
    
    # Security
    login_max_attempts: int = 5
    login_lockout_minutes: int = 15
    password_min_length: int = 8
    
    class Config:
        env_prefix = "SHOP_"


def load_config() -> Settings:
    """Load configuration from .vedas/config.yaml"""
    config_path = Path(__file__).parent.parent.parent / ".vedas" / "config.yaml"
    
    settings_dict = {}
    
    if config_path.exists():
        with open(config_path, "r") as f:
            config = yaml.safe_load(f)
            
        if config:
            # Flatten nested config
            if "app" in config:
                settings_dict["app_name"] = config["app"].get("name", "Shopping Website")
                settings_dict["debug"] = config["app"].get("debug", False)
            
            if "server" in config:
                settings_dict["frontend_port"] = config["server"].get("frontend_port", 3000)
                settings_dict["backend_port"] = config["server"].get("backend_port", 3080)
                settings_dict["nginx_port"] = config["server"].get("nginx_port", 8081)
            
            if "database" in config:
                settings_dict["database_path"] = config["database"].get("path", "data/db/shop.db")
            
            if "jwt" in config:
                settings_dict["jwt_expire_days"] = config["jwt"].get("expire_days", 7)
                settings_dict["jwt_algorithm"] = config["jwt"].get("algorithm", "HS256")
            
            if "upload" in config:
                settings_dict["upload_max_size_mb"] = config["upload"].get("max_size_mb", 5)
                settings_dict["upload_allowed_types"] = config["upload"].get("allowed_types", [])
            
            if "order" in config:
                settings_dict["payment_timeout_minutes"] = config["order"].get("payment_timeout_minutes", 30)
                settings_dict["auto_confirm_days"] = config["order"].get("auto_confirm_days", 7)
            
            if "security" in config:
                settings_dict["login_max_attempts"] = config["security"].get("login_max_attempts", 5)
                settings_dict["login_lockout_minutes"] = config["security"].get("login_lockout_minutes", 15)
                settings_dict["password_min_length"] = config["security"].get("password_min_length", 8)
    
    # Load secret key from secrecy.yaml if exists
    secrecy_path = Path("/usr/local/vedas/config/secrecy.yaml")
    if secrecy_path.exists():
        with open(secrecy_path, "r") as f:
            secrecy = yaml.safe_load(f)
            if secrecy and "jwt" in secrecy:
                settings_dict["jwt_secret_key"] = secrecy["jwt"].get("secret_key", settings_dict.get("jwt_secret_key", ""))
    
    return Settings(**settings_dict)


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings"""
    return load_config()


settings = get_settings()
