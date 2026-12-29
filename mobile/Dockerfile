FROM node:24-slim AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY app.json tsconfig.json ./
COPY app ./app
COPY assets ./assets
COPY src ./src
ARG EXPO_PUBLIC_API_URL
ARG EXPO_PUBLIC_SUPABASE_URL
ARG EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY
ARG EXPO_PUBLIC_SUPABASE_CLIENT_ID
ARG EXPO_PUBLIC_KAKAO_JS_KEY
RUN test -n "$EXPO_PUBLIC_API_URL" && test -n "$EXPO_PUBLIC_SUPABASE_URL" && \
    test -n "$EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY" && test -n "$EXPO_PUBLIC_SUPABASE_CLIENT_ID" && \
    case "$EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY" in sb_publishable_?*) true ;; *) exit 1 ;; esac && \
    CI=1 EXPO_NO_TELEMETRY=1 npm run export:web -- --max-workers 2

FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist/ /usr/share/nginx/html/
EXPOSE 8080
