# Stage 1: Build Vue frontend
FROM node:20-alpine AS frontend-builder
WORKDIR /frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# Stage 2: Python runtime
FROM python:3.13-alpine
RUN apk add --no-cache bash jq && \
    pip install --no-cache-dir flask requests openai websocket-client pyyaml gevent pytest

WORKDIR /
COPY app /app
COPY --from=frontend-builder /frontend/dist /app/static
COPY tests /tests
COPY run.sh /run.sh
RUN chmod +x /run.sh

CMD ["/run.sh"]
