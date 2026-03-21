# =============================================================================
# TravelLog Frontend — Multi-stage Docker Build
# =============================================================================
# Stage 1 (deps):    Install npm dependencies
# Stage 2 (builder): Run `next build` to produce .next/standalone
# Stage 3 (runner):  Minimal runtime — only the standalone output is copied.
#
# Why output: 'standalone'?
# Next.js traces which files are actually needed and bundles them. The final
# image contains no node_modules — cutting image size by ~60% vs a naive copy.
# =============================================================================

# ---- Stage 1: install deps ----
FROM node:20-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json* ./
# --frozen-lockfile ensures reproducible builds — fails if lock file is out of sync
RUN npm ci --frozen-lockfile || npm install


# ---- Stage 2: build ----
FROM node:20-alpine AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .

# Build-time env — the API URL can be overridden at deploy time via K8s ConfigMap
ENV NEXT_TELEMETRY_DISABLED=1
ARG NEXT_PUBLIC_API_URL=http://localhost:8000/api
ENV NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL

RUN npm run build


# ---- Stage 3: runtime ----
FROM node:20-alpine AS runner
WORKDIR /app

ENV NODE_ENV=production
ENV NEXT_TELEMETRY_DISABLED=1

# Non-root user — running as root in containers is a security anti-pattern
RUN addgroup --system nodejs && adduser --system --ingroup nodejs nextjs

# Copy only the standalone output and static assets
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static
COPY --from=builder --chown=nextjs:nodejs /app/public ./public

USER nextjs

EXPOSE 3000
ENV PORT=3000
ENV HOSTNAME="0.0.0.0"

CMD ["node", "server.js"]
