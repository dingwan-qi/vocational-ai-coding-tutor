package com.aiassistant.member2codeevaluation.model;

import java.time.OffsetDateTime;
import java.time.ZoneOffset;

/**
 * 统一接口响应结构。
 */
public class ApiResponse<T> {
    private int code;
    private String message;
    private T data;
    private String timestamp;

    public ApiResponse() {}

    public ApiResponse(int code, String message, T data, String timestamp) {
        this.code = code;
        this.message = message;
        this.data = data;
        this.timestamp = timestamp;
    }

    public static <T> ApiResponse<T> success(T data) {
        return success("success", data);
    }

    public static <T> ApiResponse<T> success(String message, T data) {
        return new ApiResponse<>(200, message, data, OffsetDateTime.now(ZoneOffset.UTC).toString());
    }

    public static <T> ApiResponse<T> failure(int code, String message, T data) {
        return new ApiResponse<>(code, message, data, OffsetDateTime.now(ZoneOffset.UTC).toString());
    }

    public int getCode() { return code; }
    public void setCode(int code) { this.code = code; }
    public String getMessage() { return message; }
    public void setMessage(String message) { this.message = message; }
    public T getData() { return data; }
    public void setData(T data) { this.data = data; }
    public String getTimestamp() { return timestamp; }
    public void setTimestamp(String timestamp) { this.timestamp = timestamp; }
}
