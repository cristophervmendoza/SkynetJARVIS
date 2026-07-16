from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..models.agent import AgentRun, AgentStep
from ..schemas.agent import AgentRunRequest, ApprovalRequest


class AgentService:
    # TODO: start_run() returns a hardcoded 3-step plan regardless of the
    # actual goal - there is no LLM call, no real planning, and approve_step()
    # does not execute anything after approval. This is a stub, moved as-is
    # per the "don't invent logic that doesn't exist" instruction.

    def __init__(self, db: AsyncSession):
        self.db = db

    async def start_run(self, user_id: str, data: AgentRunRequest) -> tuple[AgentRun, list[AgentStep]]:
        run = AgentRun(
            goal=data.goal,
            chat_id=data.chat_id,
            status="planning",
            user_id=user_id,
        )
        self.db.add(run)
        await self.db.commit()
        await self.db.refresh(run)

        steps = [
            {"action": "Analyze request", "step_number": 1, "status": "completed"},
            {"action": "Search for information", "step_number": 2, "tool": "search_web", "requires_approval": False},
            {"action": "Process and generate response", "step_number": 3, "status": "pending"},
        ]

        for step_data in steps:
            step = AgentStep(run_id=run.id, **step_data)
            self.db.add(step)

        run.status = "running"
        await self.db.commit()

        result = await self.db.execute(select(AgentRun).where(AgentRun.id == run.id))
        run = result.scalar_one()

        return run, await self._get_steps(run.id)

    async def approve_step(self, user_id: str, data: ApprovalRequest) -> tuple[AgentRun, list[AgentStep]]:
        run_result = await self.db.execute(
            select(AgentRun).where(AgentRun.id == data.run_id, AgentRun.user_id == user_id)
        )
        run = run_result.scalar_one_or_none()
        if not run:
            raise HTTPException(status_code=404, detail="Run not found")

        result = await self.db.execute(
            select(AgentStep).where(AgentStep.id == data.step_id, AgentStep.run_id == run.id)
        )
        step = result.scalar_one_or_none()
        if not step:
            raise HTTPException(status_code=404, detail="Step not found")

        step.approved = data.approved
        step.status = "approved" if data.approved else "failed"
        await self.db.commit()

        return run, await self._get_steps(run.id)

    async def list_runs(self, user_id: str) -> list[tuple[AgentRun, list[AgentStep]]]:
        result = await self.db.execute(
            select(AgentRun)
            .where(AgentRun.user_id == user_id)
            .order_by(AgentRun.started_at.desc())
            .limit(20)
        )
        runs = result.scalars().all()
        return [(run, await self._get_steps(run.id)) for run in runs]

    async def _get_steps(self, run_id: str) -> list[AgentStep]:
        steps_result = await self.db.execute(
            select(AgentStep).where(AgentStep.run_id == run_id).order_by(AgentStep.step_number)
        )
        return list(steps_result.scalars().all())
