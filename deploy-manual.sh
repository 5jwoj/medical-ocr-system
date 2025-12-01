#!/bin/bash

# 群晖 NAS 手动部署脚本 - 一步步执行
# 如果自动脚本失败，使用这个脚本

set -e

echo "======================================"
echo "医疗记录 OCR 系统 - 手动部署"
echo "======================================"
echo ""

# 检查是否为 root
if [ "$EUID" -ne 0 ]; then 
    echo "❌ 请使用 sudo 运行"
    exit 1
fi

# 获取当前目录
CURRENT_DIR=$(pwd)
echo "📍 当前目录: $CURRENT_DIR"
echo ""

# 检查必要文件
if [ ! -f "docker-compose.simple.yml" ]; then
    echo "❌ 找不到 docker-compose.simple.yml"
    echo "   请确保在项目目录下运行此脚本"
    exit 1
fi

echo "✅ 配置文件已找到"
echo ""

# 步骤 1: 停止旧容器
echo "=== 步骤 1/6: 停止旧容器 ==="
docker stop medical-ocr-backend 2>/dev/null || true
docker stop medical-ocr-frontend 2>/dev/null || true
docker rm medical-ocr-backend 2>/dev/null || true
docker rm medical-ocr-frontend 2>/dev/null || true
echo "✅ 完成"
echo ""

# 步骤 2: 删除旧镜像
echo "=== 步骤 2/6: 删除旧镜像 ==="
docker rmi medical-ocr-backend:latest 2>/dev/null || true
docker rmi medical-ocr-frontend:latest 2>/dev/null || true
docker rmi medical-ocr-system-backend 2>/dev/null || true
docker rmi medical-ocr-system-frontend 2>/dev/null || true
echo "✅ 完成"
echo ""

# 步骤 3: 创建数据目录
echo "=== 步骤 3/6: 创建数据目录 ==="
mkdir -p data/uploads data/db
chmod 777 data/uploads data/db
echo "✅ 完成"
echo ""

# 步骤 4: 构建后端镜像
echo "=== 步骤 4/6: 构建后端镜像 ==="
echo "⏱️  这可能需要 5-10 分钟..."
docker build -t medical-ocr-backend:latest -f Dockerfile.backend ./backend/
echo "✅ 后端镜像构建完成"
echo ""

# 步骤 5: 构建前端镜像
echo "=== 步骤 5/6: 构建前端镜像 ==="
echo "⏱️  这可能需要 1-2 分钟..."
docker build -t medical-ocr-frontend:latest -f Dockerfile.frontend .
echo "✅ 前端镜像构建完成"
echo ""

# 步骤 6: 启动容器
echo "=== 步骤 6/6: 启动容器 ==="

# 先启动后端
docker run -d \
  --name medical-ocr-backend \
  --network medical-ocr-network 2>/dev/null || docker network create medical-ocr-network
  
docker run -d \
  --name medical-ocr-backend \
  --network medical-ocr-network \
  -p 8000:8000 \
  -v "$CURRENT_DIR/data/uploads:/app/uploads" \
  -v "$CURRENT_DIR/data/db:/app" \
  -e DATABASE_URL=sqlite:///./medical_records.db \
  -e USE_GPU=false \
  --restart unless-stopped \
  medical-ocr-backend:latest

echo "✅ 后端容器已启动"

# 等待后端启动
echo "⏳ 等待后端启动..."
sleep 15

# 启动前端
docker run -d \
  --name medical-ocr-frontend \
  --network medical-ocr-network \
  -p 8080:80 \
  --restart unless-stopped \
  medical-ocr-frontend:latest

echo "✅ 前端容器已启动"
echo ""

# 验证
echo "======================================"
echo "📊 验证部署状态"
echo "======================================"
docker ps | grep medical-ocr

# 获取 IP
NAS_IP=$(ip route get 1 | awk '{print $7;exit}' 2>/dev/null || echo "你的NAS_IP")

echo ""
echo "======================================"
echo "✅ 部署完成！"
echo "======================================"
echo ""
echo "访问地址："
echo "  前端界面: http://$NAS_IP:8080"
echo "  API 文档: http://$NAS_IP:8000/docs"
echo ""
echo "查看日志："
echo "  docker logs -f medical-ocr-backend"
echo "  docker logs -f medical-ocr-frontend"
echo "======================================"
