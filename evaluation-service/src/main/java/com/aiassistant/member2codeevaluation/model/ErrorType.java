package com.aiassistant.member2codeevaluation.model;

public enum ErrorType {
    GRAMMAR_MISTAKE("grammar_mistake"),
    DATA_TYPE_CONFUSE("data_type_confuse"),
    LOOP_LOGIC_ERROR("loop_logic_error"),
    BRANCH_LOGIC_ERROR("branch_logic_error"),
    ARRAY_INDEX_ERROR("array_index_error"),
    FUNCTION_USE_ERROR("function_use_error"),
    ALGORITHM_LOGIC_WRONG("algorithm_logic_wrong"),

    SQL_KEYWORD_ERROR("sql_keyword_error"),
    JOIN_LOGIC_MISTAKE("join_logic_mistake"),
    GROUP_AGG_ERROR("group_agg_error"),

    HTML_TAG_SPEC_ERROR("html_tag_spec_error"),
    CSS_STYLE_RULE_ERROR("css_style_rule_error"),
    JS_LOGIC_MISTAKE("js_logic_mistake"),

    REQUEST_METHOD_MISUSE("request_method_misuse"),
    PARAM_HANDLE_ERROR("param_handle_error"),
    RESPONSE_STRUCT_ERROR("response_struct_error"),

    UNKNOWN_KNOWLEDGE_ERROR("unknown_knowledge_error");

    private final String code;

    ErrorType(String code) {
        this.code = code;
    }

    public String getCode() {
        return code;
    }
}
