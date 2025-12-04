package stirling.software.common.util;

import java.io.BufferedReader;
import java.io.File;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;

import lombok.extern.slf4j.Slf4j;

@Slf4j
public class PdfToWordConverter {

    /**
     * Python 解释器的路径。
     * 如果系统环境变量中已经配置了 python，可以直接用 "python" 或 "python3"。
     */
    private static final String PYTHON_INTERPRETER = "python3";

    /**
     * pdf2word_cli.py 脚本的路径。
     * 
     * 查找顺序：
     * 1. Docker 环境：/opt/pdf2word/pdf2word_cli.py
     * 2. 类路径同目录（开发环境）
     * 3. JAR 包同级目录
     * 4. 相对路径回退
     */
    private static String getScriptPath() {
        try {
            // 1. Docker 环境路径（优先）
            File dockerScript = new File("/opt/pdf2word/pdf2word_cli.py");
            if (dockerScript.exists()) {
                log.debug("Found script in Docker location: {}", dockerScript.getAbsolutePath());
                return dockerScript.getAbsolutePath();
            }
            
            // 2. 类资源路径（开发环境）
            try {
                File currentDir = new File(PdfToWordConverter.class.getResource("").getPath());
                File scriptFile = new File(currentDir, "pdf2word_cli.py");
                if (scriptFile.exists()) {
                    log.debug("Found script in class resource path: {}", scriptFile.getAbsolutePath());
                    return scriptFile.getAbsolutePath();
                }
            } catch (Exception e) {
                log.debug("Could not check class resource path: {}", e.getMessage());
            }
            
            // 3. JAR 包同级目录
            String classPath = PdfToWordConverter.class.getProtectionDomain()
                    .getCodeSource().getLocation().toURI().getPath();
            Path classDir = Paths.get(classPath).getParent();
            Path scriptPath = classDir.resolve("pdf2word_cli.py");
            
            if (scriptPath.toFile().exists()) {
                log.debug("Found script near JAR: {}", scriptPath.toString());
                return scriptPath.toString();
            }
            
            // 4. 回退到相对路径
            log.warn("pdf2word_cli.py not found in expected locations, using relative path");
            return "pdf2word_cli.py";
            
        } catch (Exception e) {
            log.error("Error getting script path", e);
            return "pdf2word_cli.py";
        }
    }

    /**
     * 将 PDF 转换为 Word 文档
     *
     * @param pdfPath  输入 PDF 文件的绝对路径
     * @param wordPath 输出 Word 文件的绝对路径
     * @return 转换是否成功
     */
    public static boolean convertPdfToWord(String pdfPath, String wordPath) {
        String scriptPath = getScriptPath();
        
        List<String> command = new ArrayList<>();
        command.add(PYTHON_INTERPRETER);
        command.add(scriptPath);
        command.add(pdfPath);
        command.add(wordPath);

        ProcessBuilder pb = new ProcessBuilder(command);
        
        // 合并标准错误流到标准输出流，方便调试
        pb.redirectErrorStream(true);

        Process process = null;
        try {
            log.info("Executing PDF to Word conversion: {} -> {}", pdfPath, wordPath);
            log.debug("Command: {}", String.join(" ", command));
            
            process = pb.start();

            // 读取脚本输出
            StringBuilder output = new StringBuilder();
            try (BufferedReader reader = new BufferedReader(
                    new InputStreamReader(process.getInputStream()))) {
                String line;
                while ((line = reader.readLine()) != null) {
                    log.debug("[Python]: {}", line);
                    output.append(line).append("\n");
                }
            }

            int exitCode = process.waitFor();
            if (exitCode == 0) {
                log.info("PDF to Word conversion completed successfully");
                return true;
            } else {
                log.error("PDF to Word conversion failed with exit code: {}", exitCode);
                log.error("Output: {}", output.toString());
                return false;
            }

        } catch (IOException | InterruptedException e) {
            log.error("Exception during PDF to Word conversion", e);
            if (e instanceof InterruptedException) {
                Thread.currentThread().interrupt();
            }
            return false;
        } finally {
            // Ensure process resources are properly cleaned up
            if (process != null && process.isAlive()) {
                log.debug("Destroying process as it is still alive");
                process.destroy();
                try {
                    // Wait for process to terminate gracefully, with timeout
                    if (!process.waitFor(5, java.util.concurrent.TimeUnit.SECONDS)) {
                        log.warn("Process did not terminate gracefully, forcing destruction");
                        process.destroyForcibly();
                    }
                } catch (InterruptedException e) {
                    log.warn("Interrupted while waiting for process termination", e);
                    process.destroyForcibly();
                    Thread.currentThread().interrupt();
                }
            }
        }
    }

    /**
     * 测试方法（可选）
     */
    public static void main(String[] args) {
        if (args.length != 2) {
            System.err.println("Usage: java PdfToWordConverter <input.pdf> <output.docx>");
            System.exit(1);
        }
        
        String inputPdf = args[0];
        String outputDocx = args[1];
        
        log.info("Starting conversion test: {} -> {}", inputPdf, outputDocx);
        boolean success = convertPdfToWord(inputPdf, outputDocx);
        
        if (success) {
            log.info("Test Passed!");
            System.exit(0);
        } else {
            log.error("Test Failed!");
            System.exit(1);
        }
    }
}

