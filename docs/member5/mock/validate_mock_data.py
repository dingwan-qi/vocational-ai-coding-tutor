import json
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

PROFILE_FILE = BASE_DIR / "profile_response.json"
RECOMMENDATION_FILE = BASE_DIR / "recommendation_response.json"
TEACHER_FILE = BASE_DIR / "teacher_analysis_response.json"

ALLOWED_LEVELS = {
    "beginner",
    "intermediate",
    "advanced",
}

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


def load_json(path: Path, errors: list[str]) -> dict:
    try:
        with path.open("r", encoding="utf-8-sig") as file:
            return json.load(file)
    except FileNotFoundError:
        errors.append(f"文件不存在：{path.name}")
    except json.JSONDecodeError as exc:
        errors.append(
            f"{path.name} JSON格式错误："
            f"第{exc.lineno}行，第{exc.colno}列"
        )
    return {}


def validate_response(
    data: dict,
    filename: str,
    errors: list[str],
) -> None:
    required_fields = {
        "code",
        "message",
        "data",
        "timestamp",
    }

    missing = required_fields - data.keys()
    if missing:
        errors.append(
            f"{filename}缺少统一响应字段："
            f"{sorted(missing)}"
        )

    if data.get("code") != 200:
        errors.append(f"{filename}的code应为200")

    if data.get("message") != "success":
        errors.append(
            f"{filename}的message应为success"
        )

    if not isinstance(data.get("data"), dict):
        errors.append(f"{filename}的data应为对象")


def validate_score(
    value,
    field_name: str,
    errors: list[str],
) -> None:
    if not isinstance(value, (int, float)):
        errors.append(f"{field_name}必须是数字")
        return

    if not 0 <= value <= 100:
        errors.append(
            f"{field_name}必须在0到100之间"
        )


def validate_knowledge_point(
    point: dict,
    location: str,
    errors: list[str],
) -> None:
    required_fields = {
        "knowledgePointId",
        "knowledgePointName",
    }

    missing = required_fields - point.keys()
    if missing:
        errors.append(
            f"{location}缺少知识点字段："
            f"{sorted(missing)}"
        )

    if not point.get("knowledgePointId"):
        errors.append(
            f"{location}的knowledgePointId不能为空"
        )

    if not point.get("knowledgePointName"):
        errors.append(
            f"{location}的knowledgePointName不能为空"
        )


def validate_profile(
    profile: dict,
    errors: list[str],
) -> None:
    filename = PROFILE_FILE.name
    validate_response(profile, filename, errors)

    data = profile.get("data", {})

    if not data.get("studentId"):
        errors.append(
            "profile_response.json缺少studentId"
        )

    overall_level = data.get("overallLevel")
    if overall_level not in ALLOWED_LEVELS:
        errors.append(
            "profile_response.json的overallLevel非法："
            f"{overall_level}"
        )

    validate_score(
        data.get("overallScore"),
        "profile.overallScore",
        errors,
    )

    mastery_list = data.get("knowledgeMastery")
    if not isinstance(mastery_list, list):
        errors.append(
            "profile.knowledgeMastery必须是数组"
        )
        mastery_list = []

    for index, item in enumerate(
        mastery_list,
        start=1,
    ):
        location = f"profile.knowledgeMastery[{index}]"

        validate_knowledge_point(
            item,
            location,
            errors,
        )

        validate_score(
            item.get("masteryScore"),
            f"{location}.masteryScore",
            errors,
        )

        validate_score(
            item.get("accuracy"),
            f"{location}.accuracy",
            errors,
        )

        hint_level = item.get("highestHintLevel")
        if (
            not isinstance(hint_level, int)
            or not 1 <= hint_level <= 5
        ):
            errors.append(
                f"{location}.highestHintLevel"
                "必须是1到5整数"
            )

        error_type = item.get("mainErrorType")
        if error_type not in ALLOWED_ERROR_TYPES:
            errors.append(
                f"{location}.mainErrorType非法："
                f"{error_type}"
            )

    dimensions = data.get("abilityDimensions")
    required_dimensions = {
        "programming",
        "database",
        "frontend",
        "backend",
        "debugging",
        "independentProblemSolving",
    }

    if not isinstance(dimensions, dict):
        errors.append(
            "profile.abilityDimensions必须是对象"
        )
        dimensions = {}

    missing_dimensions = (
        required_dimensions - dimensions.keys()
    )
    if missing_dimensions:
        errors.append(
            "profile缺少能力维度："
            f"{sorted(missing_dimensions)}"
        )

    for name, score in dimensions.items():
        validate_score(
            score,
            f"profile.abilityDimensions.{name}",
            errors,
        )


def validate_recommendations(
    recommendation: dict,
    errors: list[str],
) -> None:
    filename = RECOMMENDATION_FILE.name
    validate_response(
        recommendation,
        filename,
        errors,
    )

    data = recommendation.get("data", {})
    items = data.get("recommendations")

    if not isinstance(items, list):
        errors.append(
            "recommendations必须是数组"
        )
        return

    priorities = []

    for index, item in enumerate(items, start=1):
        location = f"recommendations[{index}]"

        difficulty = item.get("difficulty")
        if difficulty not in ALLOWED_DIFFICULTIES:
            errors.append(
                f"{location}.difficulty非法："
                f"{difficulty}"
            )

        priority = item.get("priority")
        if (
            not isinstance(priority, int)
            or priority < 1
        ):
            errors.append(
                f"{location}.priority必须是大于等于1的整数"
            )
        else:
            priorities.append(priority)

        knowledge_points = item.get(
            "knowledgePoints"
        )
        if not isinstance(knowledge_points, list):
            errors.append(
                f"{location}.knowledgePoints必须是数组"
            )
            knowledge_points = []

        for point_index, point in enumerate(
            knowledge_points,
            start=1,
        ):
            validate_knowledge_point(
                point,
                (
                    f"{location}.knowledgePoints"
                    f"[{point_index}]"
                ),
                errors,
            )

    if priorities != sorted(priorities):
        errors.append(
            "recommendations未按priority升序排列"
        )


def validate_teacher(
    teacher: dict,
    errors: list[str],
) -> None:
    filename = TEACHER_FILE.name
    validate_response(teacher, filename, errors)

    data = teacher.get("data", {})

    if not data.get("classId"):
        errors.append(
            "teacher_analysis缺少必填classId"
        )

    level_distribution = data.get(
        "overallLevelDistribution",
        {},
    )

    invalid_levels = (
        set(level_distribution.keys())
        - ALLOWED_LEVELS
    )
    if invalid_levels:
        errors.append(
            "教师分析包含非法overallLevel："
            f"{sorted(invalid_levels)}"
        )

    common_errors = data.get("commonErrors", [])
    if not isinstance(common_errors, list):
        errors.append(
            "teacher.commonErrors必须是数组"
        )
        common_errors = []

    for index, item in enumerate(
        common_errors,
        start=1,
    ):
        error_type = item.get(
            "possibleErrorType"
        )
        if error_type not in ALLOWED_ERROR_TYPES:
            errors.append(
                "teacher.commonErrors"
                f"[{index}]错误类型非法："
                f"{error_type}"
            )

    weak_points = data.get(
        "weakKnowledgePoints",
        [],
    )

    if not isinstance(weak_points, list):
        errors.append(
            "teacher.weakKnowledgePoints必须是数组"
        )
        weak_points = []

    for index, point in enumerate(
        weak_points,
        start=1,
    ):
        validate_knowledge_point(
            point,
            (
                "teacher.weakKnowledgePoints"
                f"[{index}]"
            ),
            errors,
        )

        validate_score(
            point.get("averageMasteryScore"),
            (
                "teacher.weakKnowledgePoints"
                f"[{index}].averageMasteryScore"
            ),
            errors,
        )

    hint_usage = data.get("hintLevelUsage", [])
    levels = []

    for index, item in enumerate(
        hint_usage,
        start=1,
    ):
        level = item.get("hintLevel")

        if (
            not isinstance(level, int)
            or not 1 <= level <= 5
        ):
            errors.append(
                "teacher.hintLevelUsage"
                f"[{index}].hintLevel必须为1到5"
            )
        else:
            levels.append(level)

    if levels != [1, 2, 3, 4, 5]:
        errors.append(
            "teacher.hintLevelUsage应包含1到5级"
        )


def main() -> int:
    errors: list[str] = []

    profile = load_json(
        PROFILE_FILE,
        errors,
    )
    recommendation = load_json(
        RECOMMENDATION_FILE,
        errors,
    )
    teacher = load_json(
        TEACHER_FILE,
        errors,
    )

    if profile:
        validate_profile(profile, errors)

    if recommendation:
        validate_recommendations(
            recommendation,
            errors,
        )

    if teacher:
        validate_teacher(teacher, errors)

    print("Mock数据校验结果")
    print(f"能力画像文件：{PROFILE_FILE.name}")
    print(
        "推荐结果文件："
        f"{RECOMMENDATION_FILE.name}"
    )
    print(
        "教师分析文件："
        f"{TEACHER_FILE.name}"
    )
    print(f"错误数量：{len(errors)}")

    for error in errors:
        print(f"- {error}")

    if errors:
        return 1

    print("全部Mock数据校验通过。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
