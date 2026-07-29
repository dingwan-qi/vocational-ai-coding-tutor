package com.aiassistant.member2codeevaluation.execution;

import java.util.Locale;
import java.util.Optional;
import java.util.regex.Pattern;

/**
 * 面向课程算法题的轻量源代码防护。它只能降低误操作风险，不能替代容器沙箱。
 */
public final class SourceSecurityValidator {
    private static final Pattern PYTHON_IMPORT = Pattern.compile(
            "(?im)^\\s*(?:from|import)\\s+(?:os|subprocess|socket|shutil|pathlib|ctypes|multiprocessing|threading|resource|signal|http|urllib|ftplib|telnetlib|ssl|asyncio)(?:\\.|\\s|$)");
    private static final Pattern PYTHON_CALL = Pattern.compile(
            "(?i)(?:\\bopen\\s*\\(|\\bexec\\s*\\(|\\beval\\s*\\(|\\bcompile\\s*\\(|\\b__import__\\s*\\(|os\\s*\\.\\s*system\\s*\\(|subprocess\\s*\\.|socket\\s*\\.)");
    private static final Pattern JAVA_IMPORT = Pattern.compile(
            "(?im)^\\s*import\\s+(?:java\\.nio\\.file|java\\.net|java\\.lang\\.reflect|javax\\.script)(?:\\.|;)");
    private static final Pattern JAVA_CALL = Pattern.compile(
            "(?i)(?:Runtime\\s*\\.\\s*getRuntime\\s*\\(|new\\s+ProcessBuilder\\s*\\(|new\\s+(?:java\\.io\\.)?(?:File|FileInputStream|FileOutputStream|FileReader|FileWriter|RandomAccessFile)\\s*\\(|System\\s*\\.\\s*getenv\\s*\\(|System\\s*\\.\\s*getProperties\\s*\\(|Class\\s*\\.\\s*forName\\s*\\()");

    private SourceSecurityValidator() {}

    public static Optional<String> validatePython(String code) {
        if (!enabled()) return Optional.empty();
        if (PYTHON_IMPORT.matcher(code).find()) {
            return Optional.of("检测到文件、网络、进程或系统资源相关模块；算法测评仅允许标准输入输出和安全标准库");
        }
        if (PYTHON_CALL.matcher(code).find()) {
            return Optional.of("检测到文件读写、动态执行、网络或系统命令调用；算法测评不允许此类操作");
        }
        return Optional.empty();
    }

    public static Optional<String> validateJava(String code) {
        if (!enabled()) return Optional.empty();
        if (JAVA_IMPORT.matcher(code).find()) {
            return Optional.of("检测到文件、网络、反射或脚本执行相关API；算法测评仅允许标准输入输出");
        }
        if (JAVA_CALL.matcher(code).find()) {
            return Optional.of("检测到进程启动、环境变量读取或反射调用；算法测评不允许此类操作");
        }
        return Optional.empty();
    }

    private static boolean enabled() {
        String value = System.getenv("EVALUATION_SOURCE_GUARD_ENABLED");
        if (value == null || value.isBlank()) return true;
        return !"false".equals(value.trim().toLowerCase(Locale.ROOT));
    }
}
