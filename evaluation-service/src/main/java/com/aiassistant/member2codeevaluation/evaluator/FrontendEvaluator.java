package com.aiassistant.member2codeevaluation.evaluator;

import com.aiassistant.member2codeevaluation.model.ErrorType;
import com.aiassistant.member2codeevaluation.model.EvaluationResult;
import org.springframework.stereotype.Component;

@Component
public class FrontendEvaluator {

    public EvaluationResult evaluate(String language, String code) {
        if (code == null || code.isBlank()) {
            return EvaluationResult.failure(
                    ErrorType.UNKNOWN_ERROR,
                    "前端代码不能为空",
                    1
            );
        }

        String normalizedLanguage = language.toLowerCase();

        if (normalizedLanguage.equals("html")) {
            return evaluateHtml(code);
        }

        if (normalizedLanguage.equals("css")) {
            return evaluateCss(code);
        }

        return evaluateJavaScript(code);
    }

    private EvaluationResult evaluateHtml(String code) {
        if (count(code, "<div") != count(code, "</div>")) {
            return EvaluationResult.failure(
                    ErrorType.FORM_VALIDATION_MISSING,
                    "div标签未正确闭合",
                    1
            );
        }

        if (count(code, "<p") != count(code, "</p>")) {
            return EvaluationResult.failure(
                    ErrorType.FORM_VALIDATION_MISSING,
                    "p标签未正确闭合",
                    1
            );
        }

        return EvaluationResult.success("HTML基础测评通过");
    }

    private EvaluationResult evaluateCss(String code) {
        if (!bracesBalanced(code)) {
            return EvaluationResult.failure(
                    ErrorType.FORM_VALIDATION_MISSING,
                    "CSS样式的大括号不匹配",
                    1
            );
        }

        if (code.contains("colour:")) {
            return EvaluationResult.failure(
                    ErrorType.FORM_VALIDATION_MISSING,
                    "CSS属性应使用color而不是colour",
                    1
            );
        }

        return EvaluationResult.success("CSS基础测评通过");
    }

    private EvaluationResult evaluateJavaScript(String code) {
        if (code.contains("while(true)")
                || code.contains("while (true)")) {
            return EvaluationResult.failure(
                    ErrorType.FORM_VALIDATION_MISSING,
                    "JavaScript中检测到可能无法结束的循环",
                    1
            );
        }

        if (!bracesBalanced(code)) {
            return EvaluationResult.failure(
                    ErrorType.FORM_VALIDATION_MISSING,
                    "JavaScript代码的大括号不匹配",
                    1
            );
        }

        return EvaluationResult.success("JavaScript基础测评通过");
    }

    private int count(String text, String keyword) {
        int count = 0;
        int index = 0;

        while ((index = text.indexOf(keyword, index)) >= 0) {
            count++;
            index += keyword.length();
        }

        return count;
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
}

