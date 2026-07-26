package com.aiassistant.member2codeevaluation.evaluator;

import com.aiassistant.member2codeevaluation.model.ErrorType;
import com.aiassistant.member2codeevaluation.model.EvaluationResult;
import org.springframework.stereotype.Component;

@Component
public class JavaEvaluator {

    public EvaluationResult evaluate(String code) {
        if (code == null || code.isBlank()) {
            return EvaluationResult.failure(
                    ErrorType.GRAMMAR_MISTAKE,
                    "Java代码不能为空",
                    1
            );
        }

        if (code.contains("<=arr.length")
                || code.contains("<=array.length")
                || code.contains("<= arr.length")
                || code.contains("<= array.length")) {
            return EvaluationResult.failure(
                    ErrorType.ARRAY_INDEX_ERROR,
                    "循环条件可能导致数组下标越界，数组最后一个下标应为 length - 1",
                    findLine(code, "<=")
            );
        }

        if (code.contains("while(true)")
                || code.contains("while (true)")) {
            return EvaluationResult.failure(
                    ErrorType.LOOP_LOGIC_ERROR,
                    "检测到可能无法结束的循环，请检查退出条件",
                    findLine(code, "while")
            );
        }

        if (code.contains("System.out.println(a-b)")
                || code.contains("System.out.println(a - b)")) {
            return EvaluationResult.failure(
                    ErrorType.ALGORITHM_LOGIC_WRONG,
                    "题目可能要求加法，但代码执行了减法",
                    findLine(code, "System.out.println")
            );
        }

        if (!bracesBalanced(code)) {
            return EvaluationResult.failure(
                    ErrorType.GRAMMAR_MISTAKE,
                    "Java代码中的大括号数量不匹配",
                    1
            );
        }

        return EvaluationResult.success("Java基础测评通过");
    }

    private boolean bracesBalanced(String code) {
        int count = 0;

        for (char character : code.toCharArray()) {
            if (character == '{') {
                count++;
            } else if (character == '}') {
                count--;
            }

            if (count < 0) {
                return false;
            }
        }

        return count == 0;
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
