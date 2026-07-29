package com.aiassistant.member2codeevaluation.execution;

import com.aiassistant.member2codeevaluation.model.ErrorType;

import java.util.regex.Pattern;

public final class WrongAnswerClassifier {
    private static final Pattern PY_RANGE_LEN_PLUS = Pattern.compile("range\\s*\\(\\s*len\\s*\\([^)]*\\)\\s*\\+\\s*1", Pattern.CASE_INSENSITIVE);
    private static final Pattern PY_RANGE_ONE_TO_VARIABLE = Pattern.compile("range\\s*\\(\\s*1\\s*,\\s*[A-Za-z_]\\w*\\s*\\)", Pattern.CASE_INSENSITIVE);
    private static final Pattern JAVA_ARRAY_LENGTH_LE = Pattern.compile("<=\\s*[A-Za-z_$][A-Za-z0-9_$]*\\.length\\b");

    private WrongAnswerClassifier() {}

    public static ErrorType classify(String language, String code) {
        String source = code == null ? "" : code;
        if ("python".equalsIgnoreCase(language) || "py".equalsIgnoreCase(language)) {
            if (PY_RANGE_LEN_PLUS.matcher(source).find() || PY_RANGE_ONE_TO_VARIABLE.matcher(source).find()) {
                return ErrorType.LOOP_LOGIC_ERROR;
            }
        }
        if ("java".equalsIgnoreCase(language) && JAVA_ARRAY_LENGTH_LE.matcher(source).find()) {
            return ErrorType.ARRAY_INDEX_ERROR;
        }
        return ErrorType.ALGORITHM_LOGIC_WRONG;
    }
}
