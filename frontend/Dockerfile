# 构建阶段
FROM node:18-alpine as builder
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

# 生产环境阶段
FROM nginx:alpine
# 将打包后的文件复制到 Nginx 的静态资源目录
COPY --from=builder /app/dist /usr/share/nginx/html
# 暴露 80 端口（可选，docker-compose.yml 里已经配置了端口映射）
EXPOSE 80
