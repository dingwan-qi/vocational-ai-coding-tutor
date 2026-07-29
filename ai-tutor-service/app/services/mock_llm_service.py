from typing import Any

from app.schemas.common import TutorRequest
from app.schemas.enums import EvaluationStatus, StudentLevel, TaskType
from app.services.prompt_service import get_task_focus
from app.services.response_parser import enforce_chat_safety, enforce_hint_safety


class MockLLMService:
    async def diagnose(self, request: TutorRequest) -> dict[str, Any]:
        task_type = request.task.task_type
        error_type = self._error_type(request)
        knowledge = self._knowledge_points(request)
        diagnosis = self._diagnosis_text(request, error_type)

        return {
            "diagnosis": diagnosis,
            "errorType": error_type,
            "knowledgePoints": knowledge,
            "possibleLocation": self._possible_location(request, task_type),
            "thinkingDirection": self._thinking_direction(task_type, error_type),
            "learningSuggestion": self._learning_suggestion(request),
        }

    async def hint(self, request: TutorRequest) -> dict[str, Any]:
        level = request.student_profile.current_hint_level
        task_type = request.task.task_type
        knowledge = self._knowledge_points(request)
        hint_map = {
            1: {
                "hint": f"请先从{get_task_focus(task_type)}这个方向检查，不要急着大改代码。",
                "question": self._guiding_question(task_type, level),
                "nextAction": "先写下你认为最可能出错的一处，再进行一次小范围修改。",
            },
            2: {
                "hint": self._level_two_explanation(request),
                "question": self._guiding_question(task_type, level),
                "nextAction": "用一个最小输入或最小交互过程验证你的判断。",
            },
            3: {
                "hint": self._level_three_location(request),
                "question": "这一处逻辑和题目要求的结束条件是否完全一致？",
                "nextAction": "只检查这一小段逻辑，不要重写整个任务。",
            },
            4: {
                "hint": "可以尝试只调整当前错误相关的表达式或参数，不需要改动整体结构。",
                "question": "这段局部修改是否只影响错误位置？",
                "nextAction": "应用局部修改后重新提交测评。",
                "codeFragment": self._code_fragment(request),
            },
            5: {
                "hint": "你已经多次尝试，可以参考完整思路，再对照自己的代码找差异。",
                "question": "参考思路中哪一步与你原来的写法不同？",
                "nextAction": "理解差异后，用自己的方式重新写一遍。",
                "referenceCode": self._reference_code(request),
                "shouldShowCode": True,
            },
        }
        data = hint_map[level]
        data.update(
            {
                "hintLevel": level,
                "shouldShowCode": data.get("shouldShowCode", False),
                "relatedKnowledgePoints": knowledge,
            }
        )
        return enforce_hint_safety(data, level)

    async def chat(self, request: TutorRequest) -> dict[str, Any]:
        level = request.student_profile.current_hint_level
        question = request.context.student_question
        asks_answer = any(word in question for word in ("答案", "完整代码", "直接给", "参考代码"))

        if asks_answer and level < 5:
            answer = "现在还不能直接给完整答案。我们先根据当前提示等级定位问题，这样你能自己完成修改。"
        elif "range" in question.lower():
            answer = "Python 的 range 通常包含开始值，但不包含结束值。例如 range(1, 5) 会走到 4。"
        elif request.task.task_type == TaskType.frontend:
            answer = "请结合 HTML 中的表单字段和 JavaScript 中绑定的事件一起看，很多交互问题来自文件之间没有正确连接。"
        elif request.task.task_type == TaskType.backend:
            answer = "后端接口问题建议按路径、请求方法、参数名和返回格式四项逐个核对。"
        else:
            answer = "请把这次问题和前面的提示连起来看，优先验证测评结果指出的关键位置。"

        data = {
            "answer": self._adapt_level(answer, request.student_profile.level),
            "hintLevel": level,
            "containsCode": False,
            "shouldShowCode": level >= 5,
            "nextAction": self._chat_next_action(request),
        }
        return enforce_chat_safety(data, level)

    async def review(self, request: TutorRequest) -> dict[str, Any]:
        hint_count = request.student_profile.hint_count
        completed_level = request.context.completed_after_hint_level
        independent = hint_count == 0 and request.evaluation_result.evaluation_status == EvaluationStatus.ACCEPTED
        weak_points = self._knowledge_points(request)
        mastered = [point for point in request.task.knowledge_points if point not in weak_points]
        if not mastered:
            mastered = ["任务基本思路"] if request.evaluation_result.evaluation_status == EvaluationStatus.ACCEPTED else []

        return {
            "summary": self._review_summary(request),
            "masteredKnowledgePoints": mastered,
            "weakKnowledgePoints": weak_points,
            "errorCause": self._error_cause(request),
            "hintCount": hint_count,
            "completedAfterHintLevel": completed_level,
            "independentCompletion": independent,
            "learningSuggestion": self._review_suggestion(request),
            "recommendedTaskType": request.task.task_type.value,
            "recommendedDifficulty": request.task.difficulty,
        }

    def _error_type(self, request: TutorRequest) -> str:
        explicit = request.evaluation_result.possible_error_type
        if explicit:
            return explicit
        mapping = {
            TaskType.algorithm: "LOOP_BOUNDARY_ERROR",
            TaskType.database: "SQL_JOIN_CONDITION_ERROR",
            TaskType.frontend: "FORM_VALIDATION_MISSING",
            TaskType.backend: "API_PARAMETER_VALIDATION_ERROR",
            TaskType.project: "FRONTEND_BACKEND_PATH_MISMATCH",
        }
        return mapping[request.task.task_type]

    def _knowledge_points(self, request: TutorRequest) -> list[str]:
        points = (
            request.evaluation_result.related_knowledge_points
            or request.student_profile.weak_knowledge_points
            or request.task.knowledge_points
        )
        return list(dict.fromkeys(points))

    def _diagnosis_text(self, request: TutorRequest, error_type: str) -> str:
        prefix = {
            StudentLevel.beginner: "先看最关键的一点：",
            StudentLevel.intermediate: "从程序逻辑看，",
            StudentLevel.advanced: "从实现结构和边界处理看，",
        }[request.student_profile.level]
        text_by_type = {
            TaskType.algorithm: "整体思路接近正确，但边界条件或循环范围可能没有覆盖题目要求。",
            TaskType.database: "SQL 的主体方向基本明确，但表之间的连接条件或筛选条件可能导致结果不准确。",
            TaskType.frontend: "页面文件之间的结构、事件绑定或表单校验可能没有形成完整闭环。",
            TaskType.backend: "接口实现的主要问题可能在参数校验、请求方法或返回格式上。",
            TaskType.project: "前端调用和后端接口之间可能存在路径、参数名或返回结构不一致。",
        }
        return f"{prefix}{text_by_type[request.task.task_type]}当前错误类型可归为 {error_type}。"

    def _possible_location(self, request: TutorRequest, task_type: TaskType) -> str:
        if request.evaluation_result.error_line:
            return f"第{request.evaluation_result.error_line}行附近"
        return {
            TaskType.algorithm: "循环或条件判断处",
            TaskType.database: "JOIN 或 WHERE 条件处",
            TaskType.frontend: "HTML表单元素、事件绑定或脚本引用处",
            TaskType.backend: "控制器参数接收和校验处",
            TaskType.project: "前端请求路径与后端路由连接处",
        }[task_type]

    def _thinking_direction(self, task_type: TaskType, error_type: str) -> str:
        return {
            TaskType.algorithm: "检查边界值、循环是否少算或多算，以及输入输出格式。",
            TaskType.database: "检查连接字段是否对应同一业务含义，避免笛卡尔积或漏数据。",
            TaskType.frontend: "检查 HTML、CSS、JS 文件是否正确引用，事件是否真正绑定到元素上。",
            TaskType.backend: "检查请求方法、参数名、参数类型和异常返回是否符合约定。",
            TaskType.project: "先核对前端请求地址与后端路由，再核对参数和返回字段。",
        }[task_type]

    def _learning_suggestion(self, request: TutorRequest) -> str:
        return self._adapt_level(
            f"建议围绕 {', '.join(self._knowledge_points(request)[:3])} 做一到两道同类练习。",
            request.student_profile.level,
        )

    def _level_two_explanation(self, request: TutorRequest) -> str:
        if request.task.task_type == TaskType.algorithm:
            return "这类错误常见原因是边界值没有包含进去，程序看起来能运行，但结果会少一部分或多一部分。"
        if request.task.task_type == TaskType.database:
            return "连接查询需要明确两张表通过哪个字段对应，否则结果行数和内容可能都不对。"
        if request.task.task_type == TaskType.frontend:
            return "前端交互通常需要 HTML 元素、JS 事件和校验逻辑三者配合，缺一项就可能没有效果。"
        if request.task.task_type == TaskType.backend:
            return "接口参数校验可以提前发现错误输入，避免服务层拿到不完整或类型不对的数据。"
        return "综合项目先看模块之间是否对得上，再看每个模块内部代码。"

    def _level_three_location(self, request: TutorRequest) -> str:
        return f"重点检查{self._possible_location(request, request.task.task_type)}，这里和测评结果最相关。"

    def _guiding_question(self, task_type: TaskType, level: int) -> str:
        questions = {
            TaskType.algorithm: "以最小输入手算一遍，程序实际处理了哪些值？",
            TaskType.database: "两张表连接时，使用的字段能唯一表达同一个对象吗？",
            TaskType.frontend: "页面元素的 id 或 name 是否和脚本中获取的一致？",
            TaskType.backend: "请求里的参数名、类型和接口定义是否完全一致？",
            TaskType.project: "前端请求的 URL 和后端实际路由是否逐字符一致？",
        }
        return questions[task_type]

    def _code_fragment(self, request: TutorRequest) -> str:
        if request.task.task_type == TaskType.algorithm and request.task.language.value == "python":
            return "range(1, n + 1)"
        if request.task.task_type == TaskType.database:
            return "ON students.class_id = classes.id"
        if request.task.task_type == TaskType.frontend:
            return "form.addEventListener('submit', validateForm)"
        if request.task.task_type == TaskType.backend:
            return "if request.name is None: ..."
        return "/api/tasks/{taskId}/submit"

    def _reference_code(self, request: TutorRequest) -> str:
        if request.task.task_type == TaskType.algorithm and request.task.language.value == "python":
            return "n = int(input())\ntotal = 0\nfor i in range(1, n + 1):\n    total += i\nprint(total)"
        return "请根据诊断结果完成对应模块的最小可行修改，并重新提交测评。"

    def _chat_next_action(self, request: TutorRequest) -> str:
        if request.task.task_type == TaskType.algorithm:
            return "请用一个小输入手算，再和程序输出对比。"
        if request.task.task_type == TaskType.project:
            return "请先记录前端请求地址、后端路由和实际报错。"
        return "请按当前提示指出的一处位置做最小修改并重新测试。"

    def _review_summary(self, request: TutorRequest) -> str:
        if request.evaluation_result.evaluation_status == EvaluationStatus.ACCEPTED:
            return "学生最终完成了任务，修改过程显示已经能根据提示定位关键问题。"
        return "学生还没有完全通过测评，需要继续围绕当前错误点进行小范围排查。"

    def _error_cause(self, request: TutorRequest) -> str:
        if request.context.initial_source_code:
            return "初始提交与最终提交存在差异，说明主要问题集中在被修改的关键逻辑上。"
        return self._thinking_direction(request.task.task_type, self._error_type(request))

    def _review_suggestion(self, request: TutorRequest) -> str:
        if request.task.task_type == TaskType.algorithm:
            return "建议继续练习边界值、循环范围和手算样例对照。"
        if request.task.task_type == TaskType.project:
            return "建议整理接口文档，把路径、方法、参数和返回字段固定下来。"
        return "建议用同类小任务巩固本次暴露出的薄弱知识点。"

    def _adapt_level(self, text: str, level: StudentLevel) -> str:
        if level == StudentLevel.beginner:
            return f"{text} 可以先一步一步看，不需要一次改很多。"
        if level == StudentLevel.intermediate:
            return f"{text} 重点对照业务规则和程序执行路径。"
        return f"{text} 同时可以关注实现边界、可维护性和后续扩展。"
