package com.aiassistant.member2codeevaluation.controller;

import com.aiassistant.member2codeevaluation.model.ApiResponse;
import com.aiassistant.member2codeevaluation.model.EvaluationRequest;
import com.aiassistant.member2codeevaluation.model.EvaluationResult;
import com.aiassistant.member2codeevaluation.service.EvaluationService;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.LinkedHashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/evaluations")
@CrossOrigin
public class EvaluationController {

    private final EvaluationService evaluationService;

    public EvaluationController(EvaluationService evaluationService) {
        this.evaluationService = evaluationService;
    }

    @GetMapping("/health")
    public ApiResponse<Map<String, Object>> health() {
        Map<String, Object> data = new LinkedHashMap<>();
        data.put("service", "member2-code-evaluation");
        data.put("status", "UP");
        data.put("port", 8002);
        data.put("message", "综合智能测评模块运行正常");
        return ApiResponse.success(data);
    }

    @PostMapping
    public ApiResponse<EvaluationResult> evaluate(@RequestBody EvaluationRequest request) {
        EvaluationResult result = evaluationService.evaluate(request);
        return ApiResponse.success(result.isSuccess() ? "evaluation completed" : "evaluation failed", result);
    }
}
