from fastapi import APIRouter, Depends

from ..dependencies import get_agent_service, get_current_user
from ..models.user import User
from ..services.agent_service import AgentService
from ..schemas.agent import AgentRunRequest, AgentRunResponse, AgentStepResponse, ApprovalRequest

router = APIRouter(prefix="/agent", tags=["agent"])


def _to_response(run, steps) -> AgentRunResponse:
    return AgentRunResponse(
        id=run.id,
        goal=run.goal,
        status=run.status,
        current_step=run.current_step,
        plan=[AgentStepResponse.model_validate(s) for s in steps],
        started_at=run.started_at,
        completed_at=run.completed_at,
    )


@router.post("/run", response_model=AgentRunResponse)
async def start_agent_run(
    data: AgentRunRequest,
    service: AgentService = Depends(get_agent_service),
    current_user: User = Depends(get_current_user),
):
    run, steps = await service.start_run(current_user.id, data)
    return _to_response(run, steps)


@router.post("/approve", response_model=AgentRunResponse)
async def approve_step(
    data: ApprovalRequest,
    service: AgentService = Depends(get_agent_service),
    current_user: User = Depends(get_current_user),
):
    run, steps = await service.approve_step(current_user.id, data)
    return _to_response(run, steps)


@router.get("/runs", response_model=list[AgentRunResponse])
async def list_runs(
    service: AgentService = Depends(get_agent_service),
    current_user: User = Depends(get_current_user),
):
    runs = await service.list_runs(current_user.id)
    return [_to_response(run, steps) for run, steps in runs]
