from __future__ import annotations

import time
from datetime import datetime
from typing import Awaitable, Callable

from app.agents.models import AgentState, AgentTrace, TraceStatus


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


class AgentExecutionError(Exception):
    pass


class BaseAgent:
    name = "BaseAgent"
    action = "execute"
    max_retries = 1

    async def run(self, state: AgentState) -> AgentState:
        return await self._with_trace(state, self._run)

    async def _run(self, state: AgentState) -> AgentState:
        raise NotImplementedError

    async def _with_trace(
        self,
        state: AgentState,
        handler: Callable[[AgentState], Awaitable[AgentState]],
    ) -> AgentState:
        started = now()
        start_time = time.perf_counter()
        retry_count = 0
        error_message: str | None = None
        status = TraceStatus.SUCCESS
        output_summary = ""

        for attempt in range(self.max_retries + 1):
            try:
                state = await handler(state)
                retry_count = attempt
                output_summary = self.output_summary(state)
                break
            except Exception as exc:
                retry_count = attempt
                error_message = str(exc)
                status = TraceStatus.DEGRADED if attempt >= self.max_retries else TraceStatus.FAILED
                if attempt >= self.max_retries:
                    state = self.fallback(state, exc)
                    output_summary = self.output_summary(state)
                    break

        finished = now()
        state.agentTrace.append(
            AgentTrace(
                agentName=self.name,
                action=self.action,
                status=status,
                startedAt=started,
                finishedAt=finished,
                durationMs=int((time.perf_counter() - start_time) * 1000),
                inputSummary=self.input_summary(state),
                outputSummary=output_summary,
                retryCount=retry_count,
                errorMessage=error_message,
            )
        )
        return state

    def input_summary(self, state: AgentState) -> str:
        return f"intent={state.intent}, codeVersion={state.codeVersion}"

    def output_summary(self, state: AgentState) -> str:
        return "completed"

    def fallback(self, state: AgentState, exc: Exception) -> AgentState:
        state.finalResponse = {
            "title": "Agent执行降级",
            "content": "当前某个Agent执行失败，系统已返回保守结果。",
            "error": str(exc),
            "shouldShowCode": False,
        }
        return state
