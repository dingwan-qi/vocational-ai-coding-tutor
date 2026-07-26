package com.aiassistant.member2codeevaluation.evaluator;

import com.aiassistant.member2codeevaluation.model.ErrorType;
import com.aiassistant.member2codeevaluation.model.EvaluationResult;
import org.springframework.stereotype.Component;

import java.util.Locale;

@Component
public class SqlEvaluator {

    public EvaluationResult evaluate(String code) {
        if (code == null || code.isBlank()) {
            return EvaluationResult.failure(
                    ErrorType.SQL_KEYWORD_ERROR,
                    "SQL语句不能为空",
                    1
            );
        }

        String upperCode = code.toUpperCase(Locale.ROOT);

        if (upperCode.contains("SELEC ")
                || upperCode.startsWith("SELEC")
                || upperCode.contains("FROMM ")
                || upperCode.contains("WHER ")) {
            return EvaluationResult.failure(
                    ErrorType.SQL_KEYWORD_ERROR,
                    "SQL关键字拼写错误",
                    1
            );
        }

        if (upperCode.contains("JOIN")
                && !upperCode.contains(" ON ")) {
            return EvaluationResult.failure(
                    ErrorType.JOIN_LOGIC_MISTAKE,
                    "JOIN查询缺少ON连接条件",
                    1
            );
        }

        if (upperCode.contains("COUNT(")
                && containsOrdinaryColumn(upperCode)
                && !upperCode.contains("GROUP BY")) {
            return EvaluationResult.failure(
                    ErrorType.GROUP_AGG_ERROR,
                    "聚合查询中包含普通字段，但未检测到GROUP BY",
                    1
            );
        }

        return EvaluationResult.success("SQL基础测评通过");
    }

    private boolean containsOrdinaryColumn(String sql) {
        int selectIndex = sql.indexOf("SELECT");
        int fromIndex = sql.indexOf("FROM");

        if (selectIndex < 0 || fromIndex < 0 || fromIndex <= selectIndex) {
            return false;
        }

        String selectPart = sql.substring(selectIndex + 6, fromIndex);
        return selectPart.contains(",");
    }
}
