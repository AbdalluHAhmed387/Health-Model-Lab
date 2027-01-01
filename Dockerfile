FROM python:3.13-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && apt-get clean
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m pulse && chown pulse /app
COPY drift.py reference.json main.py model.json scores.bin lab.py lab.json condition.txt stay.txt ./
COPY web ./web
USER pulse
EXPOSE 8743
CMD ["python","-m","uvicorn","main:app","--host","0.0.0.0","--port","8743"]

