FROM python:3.12-alpine@sha256:bc21b0346f531d55bcf3759f1f03df668fa0f0ba6bb1f5fa50f395f9dd680ea7
COPY app.py /app.py
USER 65534:65534
CMD ["python", "-IB", "/app.py"]
