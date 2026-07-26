package com.aiassistant.member2codeevaluation.evaluator;

import com.aiassistant.member2codeevaluation.model.ErrorType;
import com.aiassistant.member2codeevaluation.model.EvaluationResult;
import org.springframework.stereotype.Component;

@Component
public class PythonEvaluator {

    public EvaluationResult evaluate(String code) {
        if (code == null || code.isBlank()) {
            return EvaluationResult.failure(
                    ErrorType.GRAMMAR_MISTAKE,
                    "Python代码不能为空",
                    1
            );
        }

        String[] lines = code.split("\\R");

        for (int index = 0; index < lines.length; index++) {
            String line = lines[index].trim();

            if ((line.startsWith("for ")
                    || line.startsWith("while ")
                    || line.startsWith("if "))
                    && !line.endsWith(":")) {
                return EvaluationResult.failure(
                        ErrorType.GRAMMAR_MISTAKE,
                        "Python控制语句末尾缺少冒号",
                        index + 1
                );
            }
        }

        if (code.contains("while True:")
                && !code.contains("break")) {
            return EvaluationResult.failure(
                    ErrorType.LOOP_LOGIC_ERROR,
                    "while True循环中未检测到break，可能形成无限循环",
                    findLine(code, "while True:")
            );
        }

        if (code.contains("range(len(")
                && code.contains("+ 1")) {
            return EvaluationResult.failure(
                    ErrorType.ARRAY_INDEX_ERROR,
                    "循环范围可能超过列表最后一个下标",
                    findLine(code, "range")
            );
        }

        return EvaluationResult.success("Python基础测评通过");
    }

    private int findLine(String code, String keyword) {
        String[] lines = code.split("\\R");

        for (int index = 0; index < lines.length; index++) {
            if (lines[index].contains(keyword)) {
                return index + 1;
            }
        }

        return 1;
    }
}
