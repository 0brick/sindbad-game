# Bauverzeichnis ist das Repo, denn das Dashboard benutzt Bilder aus assets/.
# Welche Dateien hineindürfen, regelt .dockerignore im Repo-Stamm.
FROM node:26-alpine AS build
WORKDIR /app/backend
COPY backend/package.json backend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY backend ./
COPY assets/images /app/assets/images
RUN npm run build && npm prune --omit=dev

FROM node:26-alpine
ENV NODE_ENV=production
# Gleiche Ordner wie im Repo, denn der Server lädt den Kartengenerator über einen relativen Pfad.
WORKDIR /app/backend
RUN mkdir /data && chown node:node /data
COPY --from=build /app/backend/package.json ./
COPY --from=build /app/backend/node_modules ./node_modules
COPY --from=build /app/backend/admin/dist ./admin/dist
COPY packages/board/src /app/packages/board/src
COPY backend/src ./src
# Die Webfassung der App, falls gebaut. Das Symbol liegt ohnehin darin und hält den Schritt am Leben, wenn sie fehlt.
COPY app/web/favicon.png app/build/we[b] /app/app/build/web/
USER node
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --start-interval=1s \
  CMD ["node", "-e", "fetch('http://127.0.0.1:8080/healthz').then((r) => process.exit(r.ok ? 0 : 1), () => process.exit(1))"]
CMD ["node", "src/server/main.ts"]
