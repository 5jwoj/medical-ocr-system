#!/bin/bash

# 群晖 NAS 快速部署脚本
# 使用方法：
# 1. 将项目上传到群晖
# 2. SSH 连接到 NAS
# 3. 在项目目录下执行: sudo bash deploy-synology.sh
#    或指定路径: sudo bash /path/to/deploy-synology.sh

set -e

echo "======================================"
echo "医疗记录 OCR 系统 - 群晖快速部署脚本"
echo "======================================"
echo ""

# 检查是否为 root
if [ "$EUID" -ne 0 ]; then 
    echo "❌ 请使用 sudo 运行此脚本"
    echo "   sudo bash deploy-synology.sh"
    exit 1
fi

# 检查 Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker 未安装，请先安装 Container Manager"
    exit 1
fi

echo "✅ Docker 已安装"

# 自动检测项目目录
# 优先使用脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# 可能的项目路径
POSSIBLE_PATHS=(
    "$SCRIPT_DIR"
    "/volume1/docker/medical-ocr/medical-ocr-system"
    "/volume1/docker/medical-ocr/project/medical-ocr-system"
    "$(pwd)"
)

PROJECT_DIR=""
for path in "${POSSIBLE_PATHS[@]}"; do
    if [ -f "$path/docker-compose.yml" ]; then
        PROJECT_DIR="$path"
        break
    fi
done

if [ -z "$PROJECT_DIR" ]; then
    echo "❌ 无法找到项目目录！"
    echo ""
    echo "请确保："
    echo "  1. 已将整个 medical-ocr-system 文件夹上传到群晖"
    echo "  2. 在项目目录下运行此脚本"
    echo ""
    echo "示例："
    echo "  cd /volume1/docker/medical-ocr-system"
    echo "  sudo bash deploy-synology.sh"
    echo ""
    echo "或者将项目上传到以下任意位置："
    echo "  - /volume1/docker/medical-ocr/medical-ocr-system/"
    echo "  - /volume1/docker/medical-ocr/project/medical-ocr-system/"
    exit 1
fi

echo "✅ 项目目录已找到: $PROJECT_DIR"

# 进入项目目录
cd "$PROJECT_DIR"

# 创建数据目录
echo ""
echo "📁 创建数据目录..."
mkdir -p /volume1/docker/medical-ocr/uploads
mkdir -p /volume1/docker/medical-ocr/db
mkdir -p data/uploads data/db

echo "✅ 数据目录创建完成"

# 停止旧容器（如果存在）
echo ""
echo "🛑 停止旧容器..."
docker compose down 2>/dev/null || docker-compose down 2>/dev/null || true

# 清理旧镜像（可选，避免冲突）
echo ""
echo "🧹 清理旧镜像..."
docker rmi medical-ocr-backend:latest 2>/dev/null || true
docker rmi medical-ocr-frontend:latest 2>/dev/null || true

# 构建并启动
echo ""
echo "🏗️  构建 Docker 镜像（首次构建需要 10-15 分钟）..."
echo "   这取决于你的 NAS 性能和网络速度，请耐心等待..."

# 检测使用 docker compose 还是 docker-compose
if command -v "docker compose" &> /dev/null; then
    DOCKER_COMPOSE="docker compose"
else
    DOCKER_COMPOSE="docker-compose"
fi

echo "   使用命令: $DOCKER_COMPOSE"

# 构建镜像
$DOCKER_COMPOSE build --no-cache

echo ""
echo "🚀 启动服务..."
$DOCKER_COMPOSE up -d

# 等待服务启动
echo ""
echo "⏳ 等待服务启动..."
sleep 10

# 检查容器状态
echo ""
echo "📊 检查容器状态..."
docker ps | grep medical-ocr

# 获取 NAS IP
NAS_IP=$(ip route get 1 | awk '{print $7;exit}')

echo ""
echo "======================================"
echo "✅ 部署完成！"
echo "======================================"
echo ""
echo "访问地址："
echo "  前端界面: http://$NAS_IP:8080"
echo "  API 文档: http://$NAS_IP:8000/docs"
echo ""
echo "管理命令："
echo "  查看日志: docker logs -f medical-ocr-backend"
echo "  停止服务: docker compose down"
echo "  重启服务: docker compose restart"
echo ""
echo "数据位置："
echo "  上传文件: /volume1/docker/medical-ocr/uploads"
echo "  数据库:   /volume1/docker/medical-ocr/db"
echo ""
echo "详细文档: 请查看 SYNOLOGY_DEPLOY.md"
echo "======================================"
