# Backend Dockerfile - Java Spring Boot with all dependencies and build stage
# Build the application
FROM gradle:8.14-jdk21 AS build

# # 配置阿里云 Maven 镜像源以解决 TLS 握手问题和提高下载速度
# RUN mkdir -p /root/.gradle && \
#     echo "allprojects {" > /root/.gradle/init.gradle && \
#     echo "    repositories {" >> /root/.gradle/init.gradle && \
#     echo "        maven { url 'https://maven.aliyun.com/repository/public' }" >> /root/.gradle/init.gradle && \
#     echo "        maven { url 'https://maven.aliyun.com/repository/central' }" >> /root/.gradle/init.gradle && \
#     echo "        maven { url 'https://maven.aliyun.com/repository/gradle-plugin' }" >> /root/.gradle/init.gradle && \
#     echo "        mavenCentral()" >> /root/.gradle/init.gradle && \
#     echo "    }" >> /root/.gradle/init.gradle && \
#     echo "}" >> /root/.gradle/init.gradle

COPY build.gradle .
COPY settings.gradle .
COPY gradlew .
COPY gradle gradle/
COPY app/core/build.gradle core/.
COPY app/common/build.gradle common/.
COPY app/proprietary/build.gradle proprietary/.
RUN gradle build -x spotlessApply -x spotlessCheck -x test -x sonarqube || return 0
# 备注：使用系统自带的 gradle 命令，避免 gradlew 下载超时
# 原始命令（已注释）：
# RUN ./gradlew build -x spotlessApply -x spotlessCheck -x test -x sonarqube || return 0

# Set the working directory
WORKDIR /app

# Copy the entire project to the working directory
COPY . .

# 配置 Gradle 网络设置（用于步骤 4）
# 目的：增加超时时间和重试次数，应对网络不稳定
# ----------------------------------------------------------------------------
ENV GRADLE_OPTS="-Dorg.gradle.internal.http.connectionTimeout=600000 -Dorg.gradle.internal.http.socketTimeout=600000 -Dorg.gradle.internal.repository.max.retries=10 -Dorg.gradle.internal.repository.initial.backoff=2000 -Dorg.gradle.internal.repository.max.backoff=60000 -Dorg.gradle.daemon.idletimeout=10800000"


# Build the application (server-only JAR - no UI, includes security features controlled at runtime)
# Note: No 'clean' here - the first build (line 23) pre-downloads dependencies to Gradle cache,
# and this build can reuse them. Since COPY . . overwrites the build directory anyway,
# we don't need clean, and Gradle's incremental build will handle changes correctly.
RUN DISABLE_ADDITIONAL_FEATURES=false \
    STIRLING_PDF_DESKTOP_UI=false \
    ./gradlew build -x spotlessApply -x spotlessCheck -x test -x sonarqube

# Main stage
FROM alpine:3.22.1@sha256:4bcff63911fcb4448bd4fdacec207030997caf25e9bea4045fa6c8c44de311d1

# Copy necessary files
COPY scripts /scripts
COPY app/core/src/main/resources/static/fonts/*.ttf /usr/share/fonts/opentype/noto/

ARG VERSION_TAG

LABEL org.opencontainers.image.title="Stirling-PDF Backend"
LABEL org.opencontainers.image.description="Backend service for Stirling-PDF - Java Spring Boot with PDF processing capabilities"
LABEL org.opencontainers.image.source="https://github.com/Stirling-Tools/Stirling-PDF"
LABEL org.opencontainers.image.licenses="MIT"
LABEL org.opencontainers.image.vendor="Stirling-Tools"
LABEL org.opencontainers.image.url="https://www.stirlingpdf.com"
LABEL org.opencontainers.image.documentation="https://docs.stirlingpdf.com"
LABEL maintainer="Stirling-Tools"
LABEL org.opencontainers.image.authors="Stirling-Tools"
LABEL org.opencontainers.image.version="${VERSION_TAG}"
LABEL org.opencontainers.image.keywords="PDF, manipulation, backend, API, Spring Boot"

# Set Environment Variables
ENV VERSION_TAG=$VERSION_TAG \
    JAVA_BASE_OPTS="-XX:+UnlockExperimentalVMOptions -XX:MaxRAMPercentage=75 -XX:InitiatingHeapOccupancyPercent=20 -XX:+G1PeriodicGCInvokesConcurrent -XX:G1PeriodicGCInterval=10000 -XX:+UseStringDeduplication -XX:G1PeriodicGCSystemLoadThreshold=70" \
    JAVA_CUSTOM_OPTS="" \
    HOME=/home/stirlingpdfuser \
    PUID=1000 \
    PGID=1000 \
    UMASK=022 \
    PYTHONPATH=/usr/lib/libreoffice/program:/opt/venv/lib/python3.12/site-packages:/opt/pdf2word \
    UNO_PATH=/usr/lib/libreoffice/program \
    URE_BOOTSTRAP=file:///usr/lib/libreoffice/program/fundamentalrc \
    PATH=$PATH:/opt/venv/bin \
    STIRLING_TEMPFILES_DIRECTORY=/tmp/stirling-pdf \
    TMPDIR=/tmp/stirling-pdf \
    TEMP=/tmp/stirling-pdf \
    TMP=/tmp/stirling-pdf

# JDK for app and all dependencies
RUN echo "@main https://dl-cdn.alpinelinux.org/alpine/edge/main" | tee -a /etc/apk/repositories && \
    echo "@community https://dl-cdn.alpinelinux.org/alpine/edge/community" | tee -a /etc/apk/repositories && \
    echo "@testing https://dl-cdn.alpinelinux.org/alpine/edge/testing" | tee -a /etc/apk/repositories && \
    apk upgrade --no-cache -a && \
    apk add --no-cache \
    ca-certificates \
    tzdata \
    tini \
    bash \
    curl \
    shadow \
    su-exec \
    openssl \
    openssl-dev \
    openjdk21-jre \
    # Doc conversion
    gcompat \
    libc6-compat \
    libreoffice \
    ghostscript \
    fontforge \
    # pdftohtml
    poppler-utils \
    # OCR MY PDF (unpaper for descew and other advanced features)
    unpaper \
    tesseract-ocr-data-eng \
    tesseract-ocr-data-chi_sim \
	tesseract-ocr-data-deu \
	tesseract-ocr-data-fra \
	tesseract-ocr-data-por \
    ocrmypdf \
    # CV
    py3-opencv \
    python3 \
    py3-pip \
    py3-pillow@testing \
    py3-pdf2image@testing && \
    python3 -m venv /opt/venv && \
    /opt/venv/bin/pip install --upgrade pip setuptools && \
    /opt/venv/bin/pip install --no-cache-dir --upgrade unoserver weasyprint && \
    # PDF 转 Word 功能的 Python 依赖
    # 策略：使用预编译的二进制包，避免源码编译和网络超时
    # 注意：pdf2docx 0.5.8 与 PyMuPDF 1.24.x 兼容，但与 1.26.x 不兼容
    # 错误：'Rect' object has no attribute 'get_area'（PyMuPDF 1.26+ 移除了此方法）
    # 解决方案：使用兼容的 PyMuPDF 版本（1.24.x）
    # ----------------------------------------------------------------------------
    # 1. 先安装兼容版本的 PyMuPDF（强制使用预编译的 wheel 包）
    /opt/venv/bin/pip install --no-cache-dir --only-binary :all: "PyMuPDF>=1.23.0,<1.25.0" && \
    # 2. 再安装 pdf2docx（不检查依赖，因为 PyMuPDF 已安装）
    /opt/venv/bin/pip install --no-cache-dir --no-deps pdf2docx && \
    # 3. 最后安装 python-docx（Word 文档后处理库）
    /opt/venv/bin/pip install --no-cache-dir python-docx && \
    # ----------------------------------------------------------------------------
    ln -s /usr/lib/libreoffice/program/uno.py /opt/venv/lib/python3.12/site-packages/ && \
    ln -s /usr/lib/libreoffice/program/unohelper.py /opt/venv/lib/python3.12/site-packages/ && \
    ln -s /usr/lib/libreoffice/program /opt/venv/lib/python3.12/site-packages/LibreOffice && \
    mv /usr/share/tessdata /usr/share/tessdata-original && \
    mkdir -p $HOME /configs /logs /customFiles /pipeline/watchedFolders /pipeline/finishedFolders /tmp/stirling-pdf /pipeline/watchedFolders /pipeline/finishedFolders && \
    fc-cache -f -v && \
    chmod +x /scripts/* && \
    chmod +x /scripts/init.sh && \
    # User permissions
    addgroup -S stirlingpdfgroup && adduser -S stirlingpdfuser -G stirlingpdfgroup && \
    chown -R stirlingpdfuser:stirlingpdfgroup $HOME /scripts /pipeline /usr/share/fonts/opentype/noto /configs /customFiles /pipeline /tmp/stirling-pdf

# first /app directory is for the build stage, second is for the final image
COPY --from=build --chown=stirlingpdfuser:stirlingpdfgroup /app/app/core/build/libs/*.jar /app.jar
COPY --from=build --chown=stirlingpdfuser:stirlingpdfgroup /app/build/libs/restart-helper.jar /restart-helper.jar

# 将 Python 脚本复制到运行环境（pdf2word_cli.py, config.py, word_optimizer.py）
COPY --from=build --chown=stirlingpdfuser:stirlingpdfgroup /app/app/common/src/main/java/stirling/software/common/util/*.py /opt/pdf2word/

RUN chown stirlingpdfuser:stirlingpdfgroup /app.jar /restart-helper.jar

EXPOSE 8080/tcp

# Set user and run command
ENTRYPOINT ["tini", "--", "/scripts/init.sh"]
CMD ["sh", "-c", "java -Dfile.encoding=UTF-8 -Djava.io.tmpdir=/tmp/stirling-pdf -jar /app.jar & /opt/venv/bin/unoserver --port 2003 --interface 127.0.0.1"]
