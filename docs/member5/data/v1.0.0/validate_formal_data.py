import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_FILE = BASE_DIR / "knowledge_points_v1.0.0.json"
QUESTION_FILE = BASE_DIR / "question_bank_phase1_v1.0.0.json"

ALLOWED_DIFFICULTIES = {
    "basic",
    "practice",
    "advanced",
}

ALLOWED_ERROR_TYPES = {
    "grammar_mistake",
    "data_type_confuse",
    "loop_logic_error",
    "branch_logic_error",
    "array_index_error",
    "function_use_error",
    "algorithm_logic_wrong",
    "sql_keyword_error",
    "join_logic_mistake",
    "group_agg_error",
    "html_tag_spec_error",
    "css_style_rule_error",
    "js_logic_mistake",
    "request_method_misuse",
    "param_handle_error",
    "response_struct_error",
    "unknown_knowledge_error",
}

EXPECTED_TEST_CASE_FIELDS = {
    "caseId",
    "input",
    "expectedOutput",
    "score",
    "isHidden",
}

EXPECTED_KNOWLEDGE_REF_FIELDS = {
    "knowledgePointId",
    "knowledgePointName",
}

def main() -> int:
    with KNOWLEDGE_FILE.open("r", encoding="utf-8") as file:
        knowledge_data = json.load(file)

    with QUESTION_FILE.open("r", encoding="utf-8") as file:
        question_data = json.load(file)

    errors = []

    points = knowledge_data["knowledgePoints"]
    point_ids = [
        point["knowledgePointId"]
        for point in points
    ]
    point_id_set = set(point_ids)

    if len(point_ids) != len(point_id_set):
        errors.append("存在重复knowledgePointId")

    for point in points:
        invalid_error_types = (
            set(point.get("relatedErrorTypes", []))
            - ALLOWED_ERROR_TYPES
        )
        if invalid_error_types:
            errors.append(
                f"{point['knowledgePointId']}包含非法错误类型："
                f"{sorted(invalid_error_types)}"
            )

        for prerequisite in point.get("prerequisites", []):
            if prerequisite not in point_id_set:
                errors.append(
                    f"{point['knowledgePointId']}引用不存在的前置知识点："
                    f"{prerequisite}"
                )

    questions = question_data["questions"]
    task_ids = [
        question["taskId"]
        for question in questions
    ]
    if len(task_ids) != len(set(task_ids)):
        errors.append("存在重复taskId")

    case_ids = []

    for question in questions:
        task_id = question["taskId"]

        if question["difficulty"] not in ALLOWED_DIFFICULTIES:
            errors.append(
                f"{task_id}的difficulty非法"
            )

        if len(question["testCases"]) != 4:
            errors.append(
                f"{task_id}测试用例数量不是4"
            )

        total_score = 0

        for case in question["testCases"]:
            if set(case.keys()) != EXPECTED_TEST_CASE_FIELDS:
                errors.append(
                    f"{task_id}/{case.get('caseId')}字段不符合正式规范"
                )

            case_ids.append(case["caseId"])
            total_score += case["score"]

            if not isinstance(case["score"], int):
                errors.append(
                    f"{task_id}/{case['caseId']}的score不是整数"
                )

            if not 0 <= case["score"] <= 100:
                errors.append(
                    f"{task_id}/{case['caseId']}的score超出0到100"
                )

            if not isinstance(case["isHidden"], bool):
                errors.append(
                    f"{task_id}/{case['caseId']}的isHidden不是布尔值"
                )

        if total_score != 100:
            errors.append(
                f"{task_id}测试用例总分不是100"
            )

        for point in question["knowledgePoints"]:
            if set(point.keys()) != EXPECTED_KNOWLEDGE_REF_FIELDS:
                errors.append(
                    f"{task_id}的knowledgePoints结构不符合规范"
                )
            if point["knowledgePointId"] not in point_id_set:
                errors.append(
                    f"{task_id}引用不存在的知识点："
                    f"{point['knowledgePointId']}"
                )

    if len(case_ids) != len(set(case_ids)):
        errors.append("存在重复caseId")

    print(f"知识点总数：{len(points)}")
    print(f"题目总数：{len(questions)}")
    print(
        "测试用例总数："
        f"{sum(len(question['testCases']) for question in questions)}"
    )
    print(f"错误数量：{len(errors)}")

    for error in errors:
        print(f"- {error}")

    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
