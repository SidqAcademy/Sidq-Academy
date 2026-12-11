FROM python:3.12-slim
WORKDIR /app
COPY checklist.py example.json ./
USER 65534:65534
ENTRYPOINT ["python", "checklist.py"]
CMD ["example.json", "--lang", "uz"]
