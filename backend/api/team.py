from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException

from backend.data.models import TeamMember, TeamMemberCreate
from backend.db.database import get_connection
from backend.utils import utc_now

logger = logging.getLogger(__name__)

router = APIRouter(prefix='/api/team', tags=['team'])


@router.get('/members')
def list_members() -> list[TeamMember]:
    with get_connection() as conn:
        rows = conn.execute('SELECT * FROM team_members ORDER BY created_at DESC').fetchall()
    return [
        TeamMember(
            member_id=r['member_id'],
            name=r['name'],
            role=r['role'],
            email=r['email'],
            created_at=r['created_at'],
        )
        for r in rows
    ]


@router.post('/members')
def create_member(payload: TeamMemberCreate) -> TeamMember:
    now = utc_now()
    with get_connection() as conn:
        try:
            conn.execute(
                'INSERT INTO team_members VALUES (?, ?, ?, ?, ?)',
                (payload.member_id, payload.name, payload.role, payload.email, now.isoformat()),
            )
            conn.commit()
        except Exception as exc:
            logger.error('创建成员失败: %s', exc)
            raise HTTPException(status_code=400, detail=f'创建成员失败: {exc}') from exc
    return TeamMember(
        member_id=payload.member_id,
        name=payload.name,
        role=payload.role,
        email=payload.email,
        created_at=now,
    )
