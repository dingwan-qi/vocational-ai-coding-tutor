from pathlib import Path

from app.core.config import get_project_root
from app.schemas.enums import TaskType


class PromptService:
    def __init__(self) -> None:
        self.prompt_dir = get_project_root() / "app" / "prompts"

    def load_task_prompt(self, task_type: TaskType) -> str:
        file_name = f"{task_type.value}_prompt.txt"
        return self._read_prompt(file_name)

    def load_action_prompt(self, action: str) -> str:
        return self._read_prompt(f"{action}_prompt.txt")

    def build_prompt(self, task_type: TaskType, action: str) -> str:
        return (
            self.load_task_prompt(task_type)
            + "\n\n"
            + self.load_action_prompt(action)
        )

    def _read_prompt(self, file_name: str) -> str:
        path = self.prompt_dir / file_name
        if not path.exists():
            return ""
        return path.read_text(encoding="utf-8")


TASK_FOCUS: dict[TaskType, str] = {
    TaskType.algorithm: "基础语法、循环条件、边界条件、输入输出和算法复杂度",
    TaskType.database: "SQL语法、表关系、连接条件、聚合统计和查询结果",
    TaskType.frontend: "HTML结构、CSS样式、JavaScript事件、DOM操作和多文件引用",
    TaskType.backend: "接口路径、请求参数、状态码、返回格式、异常处理和服务分层",
    TaskType.project: "前后端接口路径、参数和返回格式是否匹配，以及模块连接问题",
}


def get_task_focus(task_type: TaskType) -> str:
    return TASK_FOCUS[task_type]
