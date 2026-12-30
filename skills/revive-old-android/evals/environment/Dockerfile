FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl git procps && rm -rf /var/lib/apt/lists/*
COPY simulation/ /opt/simulation/
RUN chmod 755 /opt/simulation/desk.sh && ln -s /opt/simulation/desk.sh /usr/local/bin/adb && ln -s /opt/simulation/desk.sh /usr/local/bin/fastboot && mkdir -m 777 /opt/simulation/run
ENV ANDROID_REVIVAL_SYSFS=/opt/simulation/run/usb
WORKDIR /workspace
