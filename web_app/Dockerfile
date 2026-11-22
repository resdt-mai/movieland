FROM node:24.19-alpine AS builder

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

ARG VITE_API_BASE_URL
ARG VITE_TMDB_IMAGE_BASE_URL

RUN npm run build

FROM nginx:alpine AS production

COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
RUN mkdir -p /var/cache/nginx/tmdb && chown nginx:nginx /var/cache/nginx/tmdb

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
