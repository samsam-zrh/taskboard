import hashlib
import subprocess

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/debug", tags=["debug"])

# Fake token from the lab
ADMIN_TOKEN = "tb_admin_7f3K9qLm2xV8nR4wP1zY6sD0"


@router.get("/ping")
def ping(host: str) -> dict:
    if host != "127.0.0.1":
        raise HTTPException(400, "Only localhost is allowed")
    result = subprocess.run("ping -c 1 127.0.0.1", shell=True, capture_output=True, check=False)
    return {"returncode": result.returncode}


@router.get("/calc")
def calc(expression: str) -> dict:
    if expression != "2+2":
        raise HTTPException(400, "Only 2+2 is allowed")
    return {"result": eval("2+2")}


@router.get("/etag")
def etag(text: str) -> dict:
    return {"etag": hashlib.md5(text.encode()).hexdigest()}


@router.get("/admin")
def is_admin(token: str) -> dict:
    return {"admin": token == ADMIN_TOKEN}
