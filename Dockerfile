# Build the pinned browser dependency; no Node process is needed at runtime.
FROM node:24-bookworm-slim AS browser-assets
WORKDIR /build
COPY package.json ./
COPY scripts/vendor.mjs ./scripts/vendor.mjs
COPY third-party/BABYLON-LICENSE.txt ./third-party/BABYLON-LICENSE.txt
RUN npm install --ignore-scripts --no-audit --no-fund --package-lock=false && npm run vendor

FROM python:3.13-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PORT=8080
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --create-home --uid 10001 game
COPY server.py voice.py .
COPY public ./public
COPY --from=browser-assets /build/public/vendor ./public/vendor
USER 10001
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health',timeout=3).close()"]
CMD ["python", "server.py"]
