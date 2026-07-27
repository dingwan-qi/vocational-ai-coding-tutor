package com.aiassistant.member2codeevaluation.controller;

import com.aiassistant.member2codeevaluation.model.EvaluationRequest;
import com.aiassistant.member2codeevaluation.model.EvaluationResult;
import com.aiassistant.member2codeevaluation.service.EvaluationService;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/evaluations")
@CrossOrigin
public class EvaluationController {

    private final EvaluationService evaluationService;

    public EvaluationController(EvaluationService evaluationService) {
        this.evaluationService = evaluationService;
    }

    @GetMapping("/health")
    public String health() {
        return "成员2综合智能测评模块运行正常";
    }

    @PostMapping
    public EvaluationResult evaluate(@RequestBody EvaluationRequest request) {
        return evaluationService.evaluate(request);
    }
}

