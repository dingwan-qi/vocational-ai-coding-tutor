package com.aiassistant.member2codeevaluation.service;

import com.aiassistant.member2codeevaluation.evaluator.ApiEvaluator;
import com.aiassistant.member2codeevaluation.evaluator.FrontendEvaluator;
import com.aiassistant.member2codeevaluation.evaluator.JavaEvaluator;
import com.aiassistant.member2codeevaluation.evaluator.PythonEvaluator;
import com.aiassistant.member2codeevaluation.evaluator.SqlEvaluator;
import com.aiassistant.member2codeevaluation.model.ErrorType;
import com.aiassistant.member2codeevaluation.model.EvaluationRequest;
import com.aiassistant.member2codeevaluation.model.EvaluationResult;
import org.springframework.stereotype.Service;

import java.util.Locale;

@Service
public class EvaluationService {

    private final JavaEvaluator javaEvaluator;
    private final PythonEvaluator pythonEvaluator;
    private final SqlEvaluator sqlEvaluator;
    private final FrontendEvaluator frontendEvaluator;
    private final ApiEvaluator apiEvaluator;

    public EvaluationService(
            JavaEvaluator javaEvaluator,
            PythonEvaluator pythonEvaluator,
            SqlEvaluator sqlEvaluator,
            FrontendEvaluator frontendEvaluator,
            ApiEvaluator apiEvaluator) {
        this.javaEvaluator = javaEvaluator;
        this.pythonEvaluator = pythonEvaluator;
        this.sqlEvaluator = sqlEvaluator;
        this.frontendEvaluator = frontendEvaluator;
        this.apiEvaluator = apiEvaluator;
    }

    public EvaluationResult evaluate(EvaluationRequest request) {
        if (request == null
                || request.getLanguage() == null
                || request.getLanguage().isBlank()) {
            return EvaluationResult.failure(
                    ErrorType.UNKNOWN_KNOWLEDGE_ERROR,
                    "未指定测评类型",
                    1
            );
        }

        String language = request.getLanguage()
                .trim()
                .toLowerCase(Locale.ROOT);

        EvaluationResult result = switch (language) {
            case "java" -> javaEvaluator.evaluate(request.getCode());
            case "python" -> pythonEvaluator.evaluate(request.getCode());
            case "sql" -> sqlEvaluator.evaluate(request.getCode());
            case "html", "css", "javascript", "js" ->
                    frontendEvaluator.evaluate(language, request.getCode());
            case "api", "backend" -> apiEvaluator.evaluate(request);
            default -> EvaluationResult.failure(
                    ErrorType.UNKNOWN_KNOWLEDGE_ERROR,
                    "暂不支持该测评类型：" + language,
                    1
            );
        };

        if (result.isSuccess()
                && request.getExpectedOutput() != null
                && request.getActualOutput() != null
                && !request.getExpectedOutput().equals(request.getActualOutput())) {
            result = EvaluationResult.failure(
                    ErrorType.ALGORITHM_LOGIC_WRONG,
                    "实际结果与预期结果不一致",
                    1
            );
            result.setExpectedOutput(request.getExpectedOutput());
            result.setActualOutput(request.getActualOutput());
        }

        return result;
    }
}
