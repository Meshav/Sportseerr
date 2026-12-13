FROM python:3.13-slim
WORKDIR /app
RUN groupadd -g 10001 sportseerr && useradd -u 10001 -g 10001 -M sportseerr && mkdir /data && chown 10001:10001 /data
COPY sportseerr sportseerr
COPY web web
USER 10001:10001
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 BIND=0.0.0.0 DATA_DIR=/data
EXPOSE 8788
CMD ["python", "-m", "sportseerr.server"]
