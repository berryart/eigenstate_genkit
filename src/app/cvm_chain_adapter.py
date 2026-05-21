from __future__ import annotations

from typing import Any, Literal

from cvm_chain import session_from_words
from pydantic import BaseModel, Field


CvmChainOperation = Literal["append_clause", "similar_query", "strict_query"]


class CvmChainPlan(BaseModel):
    operation: CvmChainOperation
    payload: dict[str, Any]
    limit: int = Field(default=5, ge=1)


class CvmChainRequest(BaseModel):
    words: list[str] = Field(
        default_factory=list,
        description="Current append-only token chain words in read order.",
    )
    operation: CvmChainOperation
    payload: dict[str, Any]
    limit: int = Field(default=5, ge=1)


class CvmChainResponse(BaseModel):
    operation: CvmChainOperation
    accepted: bool | None
    message: str
    words: list[str]


def cvm_chain_request_from_plan(
    *,
    words: list[str],
    plan: CvmChainPlan,
) -> CvmChainRequest:
    return CvmChainRequest(
        words=words,
        operation=plan.operation,
        payload=plan.payload,
        limit=plan.limit,
    )


def run_cvm_chain_request(request: CvmChainRequest) -> CvmChainResponse:
    session = session_from_words(request.words)

    if request.operation == "append_clause":
        accepted, message = session.append_clause_object(request.payload)
    elif request.operation == "similar_query":
        accepted = None
        message = session.similar_query_object(request.payload, limit=request.limit)
    elif request.operation == "strict_query":
        accepted = None
        message = session.query_object(request.payload)
    else:
        raise ValueError(f"unsupported cvm_chain operation: {request.operation}")

    return CvmChainResponse(
        operation=request.operation,
        accepted=accepted,
        message=message,
        words=session.words,
    )
