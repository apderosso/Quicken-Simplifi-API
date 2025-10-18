#!/usr/bin/env python3
"""
REST API wrapper for Quicken Simplifi using FastAPI.

This provides a REST API that other applications can use to interact
with Quicken Simplifi programmatically.
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr
from typing import Optional, List
import uvicorn
import os
from pathlib import Path
import tempfile
import shutil

from simplifi_api import SimplifiAPI

app = FastAPI(
    title="Quicken Simplifi REST API",
    description="Unofficial REST API for Quicken Simplifi using browser automation",
    version="1.0.0"
)


class LoginRequest(BaseModel):
    """Login credentials."""
    email: EmailStr
    password: str


class ImportRequest(BaseModel):
    """Transaction import request."""
    account_name: str


class SessionManager:
    """Manage API sessions."""

    def __init__(self):
        self.api: Optional[SimplifiAPI] = None
        self.is_authenticated = False

    async def get_api(self) -> SimplifiAPI:
        """Get or create API instance."""
        if self.api is None:
            self.api = SimplifiAPI(headless=True, slow_mo=50)
            await self.api.start()
        return self.api

    async def close(self):
        """Close API instance."""
        if self.api:
            await self.api.close()
            self.api = None
            self.is_authenticated = False


# Global session manager
session_manager = SessionManager()


@app.on_event("startup")
async def startup_event():
    """Initialize on startup."""
    print("Starting Quicken Simplifi REST API...")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    print("Shutting down...")
    await session_manager.close()


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Quicken Simplifi REST API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "authenticated": session_manager.is_authenticated
    }


@app.post("/auth/login")
async def login(credentials: LoginRequest):
    """
    Login to Quicken Simplifi.

    Args:
        credentials: Email and password

    Returns:
        Success status and message
    """
    try:
        api = await session_manager.get_api()
        success = await api.login(credentials.email, credentials.password)

        if success:
            session_manager.is_authenticated = True
            return {
                "success": True,
                "message": "Login successful"
            }
        else:
            raise HTTPException(status_code=401, detail="Login failed")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/auth/logout")
async def logout():
    """
    Logout and close browser session.

    Returns:
        Success status
    """
    try:
        await session_manager.close()
        return {
            "success": True,
            "message": "Logged out successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/transactions/import")
async def import_transactions(
    account_name: str = Form(...),
    file: UploadFile = File(...)
):
    """
    Import transactions from CSV file.

    Args:
        account_name: Name of the account to import into
        file: CSV file with transactions in Simplifi format

    Returns:
        Success status and details
    """
    if not session_manager.is_authenticated:
        raise HTTPException(status_code=401, detail="Not authenticated. Please login first.")

    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File must be a CSV")

    try:
        # Save uploaded file to temporary location
        with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp_file:
            shutil.copyfileobj(file.file, tmp_file)
            tmp_path = tmp_file.name

        try:
            api = await session_manager.get_api()
            success = await api.import_transactions(account_name, tmp_path)

            if success:
                return {
                    "success": True,
                    "message": f"Transactions imported to {account_name}",
                    "filename": file.filename
                }
            else:
                raise HTTPException(status_code=500, detail="Import failed")

        finally:
            # Cleanup temporary file
            Path(tmp_path).unlink(missing_ok=True)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/accounts")
async def get_accounts():
    """
    Get list of accounts.

    Returns:
        List of accounts with details
    """
    if not session_manager.is_authenticated:
        raise HTTPException(status_code=401, detail="Not authenticated. Please login first.")

    try:
        api = await session_manager.get_api()
        accounts = await api.get_accounts()

        return {
            "success": True,
            "count": len(accounts),
            "accounts": accounts
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/accounts/{account_name}/transactions")
async def get_transactions(account_name: str, limit: int = 100):
    """
    Get transactions for a specific account.

    Args:
        account_name: Name of the account
        limit: Maximum number of transactions to return

    Returns:
        List of transactions
    """
    if not session_manager.is_authenticated:
        raise HTTPException(status_code=401, detail="Not authenticated. Please login first.")

    try:
        api = await session_manager.get_api()
        transactions = await api.get_transactions(account_name, limit)

        return {
            "success": True,
            "account": account_name,
            "count": len(transactions),
            "transactions": transactions
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/screenshot")
async def take_screenshot(filename: str = "screenshot.png"):
    """
    Take a screenshot of the current page (for debugging).

    Args:
        filename: Output filename

    Returns:
        Success status
    """
    if not session_manager.is_authenticated:
        raise HTTPException(status_code=401, detail="Not authenticated. Please login first.")

    try:
        api = await session_manager.get_api()
        await api.screenshot(filename)

        return {
            "success": True,
            "message": f"Screenshot saved to {filename}"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def main():
    """Run the API server."""
    port = int(os.getenv('PORT', '8000'))
    uvicorn.run(
        "simplifi_rest_api:app",
        host="0.0.0.0",
        port=port,
        reload=True
    )


if __name__ == '__main__':
    main()
