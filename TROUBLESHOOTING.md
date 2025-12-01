# 群晖 NAS 故障排除指南 🔧

## 常见错误及解决方案

### 错误 1: pull access denied for medical-ocr-frontend

```
Error response from daemon: pull access denied for medical-ocr-frontend, 
repository does not exist or may require 'docker login'
```

**原因**：Docker 尝试从 Docker Hub 拉取镜像，但这些镜像需要本地构建。

**解决方案**：

```bash
cd /volume1/docker/medical-ocr-system

# 方案 1: 使用标准 docker-compose.yml（推荐）
docker compose down
docker compose build --no-cache
docker compose up -d

# 方案 2: 如果使用 docker-compose 命令
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### 错误 2: 无法找到 docker compose 命令

```
zsh: command not found: docker compose
```

**解决方案**：

尝试使用 `docker-compose`（带连字符）：

```bash
docker-compose --version
docker-compose build
docker-compose up -d
```

如果都不行，需要更新 Container Manager 套件。

### 错误 3: 构建超时或网络错误

```
ERROR: failed to solve: failed to fetch
```

**解决方案**：

1. **配置镜像加速**

```bash
# 编辑 Docker 配置
sudo vim /var/packages/ContainerManager/etc/dockerd.json

# 添加以下内容
{
  "registry-mirrors": [
    "https://docker.mirrors.ustc.edu.cn",
    "https://registry.docker-cn.com"
  ]
}

# 重启 Container Manager
sudo synoservicectl --restart pkgctl-ContainerManager
```

2. **增加构建超时时间**

```bash
export COMPOSE_HTTP_TIMEOUT=300
docker compose build
```

### 错误 4: 内存不足

```
137 (OOM killed)
```

**解决方案**：

1. **临时释放内存**

关闭其他套件和服务，释放内存后重试。

2. **调整资源限制**

编辑 `docker-compose.yml`：

```yaml
# 降低内存限制
backend:
  deploy:
    resources:
      limits:
        memory: 1G  # 从 2G 降到 1G
```

### 错误 5: 权限被拒绝

```
Permission denied
```

**解决方案**：

```bash
# 修复权限
sudo chown -R root:root /volume1/docker/medical-ocr-system
sudo chmod -R 755 /volume1/docker/medical-ocr-system

# 再次运行
cd /volume1/docker/medical-ocr-system
bash deploy-synology.sh
```

### 错误 6: 端口已被占用

```
Bind for 0.0.0.0:8080 failed: port is already allocated
```

**解决方案**：

**方案 1：修改端口**

编辑 `docker-compose.yml`：

```yaml
frontend:
  ports:
    - "8081:80"  # 改为 8081 或其他未占用端口
```

**方案 2：停止占用端口的服务**

```bash
# 查看占用端口的进程
sudo netstat -tulpn | grep 8080

# 或使用 lsof
sudo lsof -i :8080
```

### 错误 7: 容器无法启动

**检查日志**：

```bash
# 查看所有容器
docker ps -a

# 查看后端日志
docker logs medical-ocr-backend

# 查看前端日志  
docker logs medical-ocr-frontend

# 实时查看日志
docker logs -f medical-ocr-backend
```

**常见原因**：

1. **数据目录权限问题**

```bash
mkdir -p data/uploads data/db
chmod 777 data/uploads data/db
```

2. **配置文件错误**

检查 `docker-compose.yml` 格式是否正确。

### 错误 8: PaddleOCR 安装失败

```
ERROR: Could not find a version that satisfies the requirement paddleocr
```

**解决方案**：

使用国内 PyPI 镜像：

编辑 `backend/requirements.txt`，在开头添加：

```bash
# 或在构建时指定镜像
docker compose build --build-arg PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
```

---

## 快速诊断命令

### 检查系统状态

```bash
# 检查 Docker 版本
docker --version

# 检查容器状态
docker ps -a

# 检查镜像
docker images | grep medical-ocr

# 检查网络
docker network ls

# 检查资源占用
docker stats --no-stream
```

### 完全重置

如果一切都失败了，完全重置：

```bash
# 停止并删除所有容器
docker compose down -v

# 删除镜像
docker rmi medical-ocr-backend:latest
docker rmi medical-ocr-frontend:latest

# 清理 Docker 缓存
docker system prune -a

# 重新开始
bash deploy-synology.sh
```

---

## 手动构建步骤

如果自动脚本失败，手动执行：

```bash
cd /volume1/docker/medical-ocr-system

# 1. 构建后端镜像
cd backend
docker build -t medical-ocr-backend:latest -f ../Dockerfile.backend .

# 2. 构建前端镜像
cd ..
docker build -t medical-ocr-frontend:latest -f Dockerfile.frontend .

# 3. 创建数据目录
mkdir -p data/uploads data/db

# 4. 启动服务
docker compose up -d
```

---

## 获取帮助

如果以上方案都无法解决问题：

1. **查看完整日志**

```bash
docker compose logs > logs.txt
cat logs.txt
```

2. **检查系统资源**

```bash
free -h  # 查看内存
df -h    # 查看磁盘空间
```

3. **验证文件完整性**

```bash
ls -la /volume1/docker/medical-ocr-system/
ls -la /volume1/docker/medical-ocr-system/backend/
ls -la /volume1/docker/medical-ocr-system/frontend/
```

确保所有文件都已正确上传。
