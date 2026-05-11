from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel

from app.core.dependencies import get_current_user
from app.models.user import UserResponse
from app.services.auth_service import kakao_login

router = APIRouter()


class KakaoCodeBody(BaseModel):
    code: str | None = None


@router.post("/kakao")
async def kakao_auth(
    code: str | None = Query(None, description="카카오 인가 코드 (query param)"),
    body: KakaoCodeBody | None = None,
):
    """
    카카오 인가 코드로 로그인/회원가입 처리 후 JWT 발급

    - 신규 유저: DB insert 후 토큰 반환
    - 기존 유저: last_login 갱신 후 토큰 반환
    - code는 query param(?code=) 또는 JSON body({"code": "..."}) 모두 허용
    """
    actual_code = code or (body.code if body else None)
    if not actual_code:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="code가 필요합니다. query param 또는 body로 전달해주세요.",
        )
    return await kakao_login(actual_code)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    """현재 로그인한 유저 정보 반환"""
    return current_user
