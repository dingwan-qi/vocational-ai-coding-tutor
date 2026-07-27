package com.aiassistant.member2codeevaluation.evaluator;

import com.aiassistant.member2codeevaluation.model.ErrorType;
import com.aiassistant.member2codeevaluation.model.EvaluationRequest;
import com.aiassistant.member2codeevaluation.model.EvaluationResult;
import org.springframework.stereotype.Component;

@Component
public class ApiEvaluator {

    public EvaluationResult evaluate(EvaluationRequest request) {
        if (request.getExpectedMethod() != null
                && request.getActualMethod() != null
                && !request.getExpectedMethod().equalsIgnoreCase(request.getActualMethod())) {
            return EvaluationResult.failure(
                    ErrorType.API_PATH_MISMATCH,
                    "请求方式错误，预期为 "
                            + request.getExpectedMethod()
                            + "，实际为 "
                            + request.getActualMethod(),
                    1
            );
        }

        if (request.getExpectedStatus() != null
                && request.getActualStatus() != null
                && !request.getExpectedStatus().equals(request.getActualStatus())) {
            return EvaluationResult.failure(
                    ErrorType.PARAMETER_VALIDATION_ERROR,
                    "响应状态码不正确，预期为 "
                            + request.getExpectedStatus()
                            + "，实际为 "
                            + request.getActualStatus(),
                    1
            );
        }

        if (request.getCode() == null
                || request.getCode().isBlank()) {
            return EvaluationResult.failure(
                    ErrorType.PARAMETER_VALIDATION_ERROR,
                    "接口参数或响应内容不能为空",
                    1
            );
        }

        return EvaluationResult.success("后端接口基础测评通过");
    }
}

