"""Authentication stub for the S2-IAM dependency.

The production platform resolves the caller through S2-IAM (token introspection
+ data scope). This service only needs org_id, user_id and role, so the stub
accepts three trusted headers injected by the gateway:

    X-Org-Id:  organisation UUID (data scope)
    X-User-Id: caller UUID
    X-User-Role: one of podcast_viewer / podcast_editor / podcast_admin / org_admin

Integration point: replace get_principal() with the S2-IAM token verifier. The
rest of the code only depends on the returned Principal object.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass

from fastapi import Header, HTTPException

ROLE_RANK = {
    "podcast_viewer": 10,
    "podcast_editor": 20,
    "podcast_admin": 30,
    "org_admin": 40,
}

REQUIRED_RANK = ROLE_RANK["podcast_viewer"]


@dataclass(frozen=True)
class Principal:
    org_id: uuid.UUID
    user_id: uuid.UUID
    role: str

    @property
    def rank(self) -> int:
        return ROLE_RANK[self.role]


def _unauthorized(code: str, message: str) -> HTTPException:
    return HTTPException(status_code=401, detail={"code": code, "message": message})


def get_principal(
    x_org_id: str | None = Header(default=None, alias="X-Org-Id"),
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
    x_user_role: str | None = Header(default=None, alias="X-User-Role"),
) -> Principal:
    if not x_org_id or not x_user_id or not x_user_role:
        raise _unauthorized(
            "missing_credentials",
            "X-Org-Id, X-User-Id and X-User-Role headers are required",
        )
    try:
        org_id = uuid.UUID(x_org_id)
        user_id = uuid.UUID(x_user_id)
    except ValueError as exc:
        raise _unauthorized("invalid_credentials", "headers are not valid UUIDs") from exc

    role = x_user_role.strip().lower()
    rank = ROLE_RANK.get(role)
    if rank is None:
        raise HTTPException(
            status_code=403,
            detail={"code": "role_not_allowed", "role": role},
        )
    if rank < REQUIRED_RANK:
        raise HTTPException(
            status_code=403,
            detail={"code": "insufficient_role", "required": "podcast_viewer", "role": role},
        )
    return Principal(org_id=org_id, user_id=user_id, role=role)
