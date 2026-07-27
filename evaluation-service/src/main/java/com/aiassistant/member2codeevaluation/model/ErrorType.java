package com.aiassistant.member2codeevaluation.model;

public enum ErrorType {
    SYNTAX_ERROR("SYNTAX_ERROR"),
    LOOP_BOUNDARY_ERROR("LOOP_BOUNDARY_ERROR"),
    INDEX_OUT_OF_RANGE("INDEX_OUT_OF_RANGE"),
    NULL_POINTER_ERROR("NULL_POINTER_ERROR"),
    SQL_SYNTAX_ERROR("SQL_SYNTAX_ERROR"),
    SQL_JOIN_ERROR("SQL_JOIN_ERROR"),
    FORM_VALIDATION_MISSING("FORM_VALIDATION_MISSING"),
    PARAMETER_VALIDATION_ERROR("PARAMETER_VALIDATION_ERROR"),
    API_PATH_MISMATCH("API_PATH_MISMATCH"),
    UNKNOWN_ERROR("UNKNOWN_ERROR");

    private final String code;

    ErrorType(String code) {
        this.code = code;
    }

    public String getCode() {
        return code;
    }
}

