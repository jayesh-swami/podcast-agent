# Next.js frontend. Build from the repo root.
FROM docker.io/library/node:24-slim

WORKDIR /app
COPY podcast_agent/frontend/package.json podcast_agent/frontend/package-lock.json ./
RUN npm ci

COPY podcast_agent/frontend ./
# next.config.ts reads API_URL when building, so it's a build argument.
ARG API_URL=http://api:8000
ENV API_URL=$API_URL
RUN npm run build

CMD ["npm", "start"]
