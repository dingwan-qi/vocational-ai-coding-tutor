package com.aiassistant.member2codeevaluation.service;

import com.aiassistant.member2codeevaluation.evaluator.*;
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

    public EvaluationService(JavaEvaluator javaEvaluator, PythonEvaluator pythonEvaluator,
                             SqlEvaluator sqlEvaluator, FrontendEvaluator frontendEvaluator,
                             ApiEvaluator apiEvaluator) {
        this.javaEvaluator = javaEvaluator;
        this.pythonEvaluator = pythonEvaluator;
        this.sqlEvaluator = sqlEvaluator;
        this.frontendEvaluator = frontendEvaluator;
        this.apiEvaluator = apiEvaluator;
    }

    public EvaluationResult evaluate(EvaluationRequest request) {
        if (request == null || request.getLanguage() == null || request.getLanguage().isBlank()) {
            return EvaluationResult.verdict("SYSTEM_ERROR", ErrorType.UNKNOWN_KNOWLEDGE_ERROR, "未指定测评类型");
        }
        String language = request.getLanguage().trim().toLowerCase(Locale.ROOT);
        return switch (language) {
            case "java" -> javaEvaluator.evaluate(request);
            case "python", "py" -> pythonEvaluator.evaluate(request);
            case "sql" -> sqlEvaluator.evaluate(request);
            case "html", "css", "javascript", "js" -> frontendEvaluator.evaluate(language, request.getCode());
            case "api", "backend" -> apiEvaluator.evaluate(request);
            default -> EvaluationResult.verdict("SYSTEM_ERROR", ErrorType.UNKNOWN_KNOWLEDGE_ERROR,
                    "暂不支持该测评类型：" + language);
        };
    }
}
