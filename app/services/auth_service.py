import logging
from datetime import datetime, timezone

import httpx
from fastapi import HTTPException, status

from app.core.config import settings
from app.core.security import create_access_token
from app.db.supabase import get_supabase

logger = logging.getLogger(__name__)

KAKAO_TOKEN_URL = "https://kauth.kakao.com/oauth/token"
KAKAO_USER_URL = "https://kapi.kakao.com/v2/user/me"


async def _fetch_kakao_token(code: str) -> str:
    """인가 코드로 카카오 액세스 토큰 교환"""
    payload = {
        "grant_type": "authorization_code",
        "client_id": settings.KAKAO_REST_API_KEY,
        "client_secret": settings.KAKAO_CLIENT_SECRET,
        "redirect_uri": settings.KAKAO_REDIRECT_URI,
        "code": code,
    }
    logger.info("[Kakao] 토큰 교환 요청 — redirect_uri=%s", settings.KAKAO_REDIRECT_URI)

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            KAKAO_TOKEN_URL,
            data=payload,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )

    if resp.status_code != 200:
        logger.error(
            "[Kakao] 토큰 발급 실패 — status=%s, body=%s",
            resp.status_code,
            resp.text,
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"카카오 토큰 발급에 실패했습니다. ({resp.status_code}: {resp.text})",
        )

    return resp.json()["access_token"]


async def _fetch_kakao_user(kakao_access_token: str) -> dict:
    """카카오 액세스 토큰으로 유저 프로필 조회"""
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            KAKAO_USER_URL,
            headers={"Authorization": f"Bearer {kakao_access_token}"},
        )

    if resp.status_code != 200:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="카카오 유저 정보 조회에 실패했습니다.",
        )

    data = resp.json()
    kakao_id = str(data["id"])
    nickname = (
        data.get("kakao_account", {})
        .get("profile", {})
        .get("nickname", f"user_{kakao_id[-4:]}")
    )
    return {"kakao_id": kakao_id, "nickname": nickname}


def _upsert_user(kakao_id: str, nickname: str) -> dict:
    """DB에 유저 upsert 후 레코드 반환"""
    supabase = get_supabase()
    now = datetime.now(timezone.utc).isoformat()

    # 기존 유저 조회
    existing = (
        supabase.table("users")
        .select("*")
        .eq("kakao_id", kakao_id)
        .maybe_single()
        .execute()
    )

    if existing and existing.data:
        # last_login 갱신
        supabase.table("users").update({"last_login": now}).eq("kakao_id", kakao_id).execute()
    else:
        # 신규 가입
        supabase.table("users").insert({"kakao_id": kakao_id, "nickname": nickname, "last_login": now}).execute()

    # insert/update 후 별도 조회 (supabase-py 2.x는 .select() 체이닝 미지원)
    result = (
        supabase.table("users")
        .select("*")
        .eq("kakao_id", kakao_id)
        .maybe_single()
        .execute()
    )

    if not result or not result.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="유저 저장에 실패했습니다.",
        )

    return result.data


async def kakao_login(code: str) -> dict:
    """카카오 인가 코드 → JWT 발급까지 전 과정"""
    kakao_access_token = await _fetch_kakao_token(code)
    kakao_profile = await _fetch_kakao_user(kakao_access_token)
    user = _upsert_user(kakao_profile["kakao_id"], kakao_profile["nickname"])
    access_token = create_access_token(subject=user["id"])
    return {"access_token": access_token, "token_type": "bearer", "user": user}
