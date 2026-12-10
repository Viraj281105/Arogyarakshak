# syntax=docker/dockerfile:1
# ArogyaRakshak web image (Next.js). Build context: ./apps/web.
#
# NEXT_PUBLIC_API_URL is inlined into the browser bundle at BUILD time; pass it as a
# build arg for anything other than the local default (http://localhost:47101).
# NEXT_PUBLIC_API_URL=same-origin makes the browser call /api on whatever host served the
# page: one image for any domain behind the Caddy proxy (the release image is built this way).

# ── build ──────────────────────────────────────────────────────────────────────────────
# Also the target `docker compose` uses for `next dev` (full source + dev dependencies).
FROM node:20-alpine AS build
WORKDIR /app
ARG NEXT_PUBLIC_API_URL
ENV NEXT_PUBLIC_API_URL=${NEXT_PUBLIC_API_URL} \
    NEXT_TELEMETRY_DISABLED=1

COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build \
    && npm prune --omit=dev

# ── runtime ────────────────────────────────────────────────────────────────────────────
FROM node:20-alpine AS runtime
WORKDIR /app
ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1

# Unprivileged runtime user; the app files stay root-owned and read-only to it. Next.js
# only writes its image/ISR cache under .next/cache, which is made writable.
RUN addgroup --system --gid 10001 app \
    && adduser --system --uid 10001 --ingroup app app

# The runtime never needs npm: the server starts with `node` directly (CMD below). npm, npx and
# corepack ship with the base image together with their own dependencies, which lag behind
# security fixes (cross-spawn 7.0.3 and tar 6.2.1 in node:20-alpine on 2026-12-10, both
# critical), so they are removed. The build stage keeps npm for `npm ci` and `npm run dev`.
RUN rm -rf /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/corepack \
        /usr/local/bin/npm /usr/local/bin/npx /usr/local/bin/corepack /opt/yarn* \
        /usr/local/bin/yarn /usr/local/bin/yarnpkg

COPY --from=build /app/package.json /app/package-lock.json ./
# Dev dependencies are not pruned yet: next.config.ts is loaded at start-up and pruning
# has not been verified against it in a running container. Measure before shrinking.
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app/.next ./.next
COPY --from=build /app/next.config.ts ./next.config.ts
# `next start` serves /brand and /icons from here; without it the logo and icons are 404.
COPY --from=build /app/public ./public
RUN mkdir -p .next/cache && chown -R app:app .next/cache

USER app
EXPOSE 47100

HEALTHCHECK --interval=15s --timeout=5s --start-period=30s --retries=3 \
    CMD ["node", "-e", "fetch('http://127.0.0.1:47100/').then(r => process.exit(r.ok ? 0 : 1)).catch(() => process.exit(1))"]

# Production build, same as `npm run start` (`next start -p 47100`) without npm in the image.
# docker-compose.yml runs the build stage with `npm run dev` for hot reload instead.
CMD ["node", "node_modules/next/dist/bin/next", "start", "-p", "47100", "--hostname", "0.0.0.0"]
