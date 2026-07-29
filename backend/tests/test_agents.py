import asyncio

from app.agents.controller_agent import ControllerAgent
from app.agents.interaction_agent import InteractionAgent
from app.agents.knowledge_base import retrieve
from app.agents.models import AgentIntent, AgentState
from app.agents.orchestrator import multi_agent_orchestrator
from app.agents.evaluation_agent import build_candidate_fix, infer_changed_concepts
from app.agents.models import AgentProcessRequest


def test_interaction_agent_identifies_debug_code():
    state = AgentState(
        submission={"sourceCode": "print(1)"},
        dialogHistory=[{"role": "student", "content": "帮我看看哪里错了"}],
    )
    result = asyncio.run(InteractionAgent().run(state))
    assert result.intent == AgentIntent.DEBUG_CODE


def test_controller_routes_knowledge_question_without_evaluation():
    state = AgentState(intent=AgentIntent.ASK_KNOWLEDGE)
    result = asyncio.run(ControllerAgent().run(state))
    assert result.agentPlan == ["RetrievalAgent", "AnalysisTutorAgent"]


def test_retrieval_hits_python_syntax():
    hits = retrieve("Python if 语句缺少冒号 SyntaxError", "beginner")
    assert hits
    assert hits[0]["knowledgeId"] == "python_syntax_colon"


def test_candidate_fix_is_internal_and_covers_grade_case():
    wrong = "if score > 85\n    excellent_count += 1\naverage = total / (n - 1)\nsorted_scores = scores.sort(reverse=True)"
    fixed = build_candidate_fix(wrong, "python")
    concepts = infer_changed_concepts(wrong, fixed)
    assert "if score >= 85:" in fixed
    assert "average = total / n" in fixed
    assert "sorted_scores = sorted(scores, reverse=True)" in fixed
    assert concepts


def test_full_knowledge_flow_generates_trace():
    request = AgentProcessRequest(
        studentId="5",
        message="Python if为什么要写冒号？",
        currentHintLevel=1,
        submission={},
    )
    state = asyncio.run(multi_agent_orchestrator.process(request))
    assert state.intent == AgentIntent.ASK_KNOWLEDGE
    assert "CodeEvaluationAgent" not in state.agentPlan
    assert state.retrievedKnowledge
    assert len(state.agentTrace) >= 3
