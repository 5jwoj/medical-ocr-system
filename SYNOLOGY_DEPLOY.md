# 医疗记录 OCR 识别系统 - 群晖 NAS 部署指南

> [!IMPORTANT]
> 本指南专门针对群晖 NAS（Synology DSM）环境编写，包含详细的 Container Manager 操作步骤。

## 📋 目录

- [系统要求](#系统要求)
- [准备工作](#准备工作)
- [方法一：使用 SSH 部署（推荐）](#方法一使用-ssh-部署推荐)
- [方法二：使用 Container Manager 图形界面](#方法二使用-container-manager-图形界面)
- [访问应用](#访问应用)
- [日常管理](#日常管理)
- [性能优化](#性能优化)
- [故障排除](#故障排除)

---

## 系统要求

### 硬件要求

| 项目 | 最低配置 | 推荐配置 |
|------|---------|---------|
| CPU | 2核心 | 4核心+ |
| 内存 | 4GB | 8GB+ |
| 存储空间 | 10GB | 20GB+ |
| DSM 版本 | DSM 7.0+ | DSM 7.2+ |

### 软件要求

- ✅ 已安装 **Container Manager** 套件（原 Docker 套件）
- ✅ 已启用 **SSH** 服务（方法一需要）
- ✅ 拥有管理员权限

---

## 准备工作

### 1. 安装 Container Manager

1. 打开 **套件中心**
2. 搜索 "Container Manager"
3. 点击 **安装**
4. 等待安装完成

### 2. 创建数据目录

通过 **File Station** 创建以下目录结构：

```
/volume1/docker/
└── medical-ocr/
    ├── project/          # 项目代码目录
    ├── uploads/          # 上传文件目录
    └── db/              # 数据库目录
```

**操作步骤**：
1. 打开 **File Station**
2. 导航到 `docker` 文件夹（没有则创建）
3. 创建 `medical-ocr` 文件夹
4. 在其中创建 `project`、`uploads`、`db` 三个子文件夹

### 3. 上传项目文件

**方法 1：使用 File Station**
1. 将整个项目文件夹压缩为 `.zip` 文件
2. 通过 File Station 上传到 `/volume1/docker/medical-ocr/project/`
3. 右键解压缩

**方法 2：使用 SSH/SCP**
```bash
# 在你的电脑上执行
scp -r medical-ocr-system admin@你的NAS IP:/volume1/docker/medical-ocr/project/
```

---

## 方法一：使用 SSH 部署（推荐）

### 优点
- ✅ 快速简单
- ✅ 一键启动
- ✅ 易于管理和更新

### 步骤

#### 1. 启用 SSH

1. 打开 **控制面板** > **终端机和 SNMP**
2. 勾选 **启动 SSH 功能**
3. 端口保持默认 22

#### 2. 连接到 NAS

```bash
# 在电脑终端执行
ssh admin@你的NAS_IP地址

# 输入管理员密码
```

#### 3. 切换到 root 用户

```bash
sudo -i
# 再次输入密码
```

#### 4. 导航到项目目录

```bash
cd /volume1/docker/medical-ocr/project/medical-ocr-system
```

#### 5. 创建数据目录

```bash
mkdir -p data/uploads data/db
```

#### 6. 构建并启动服务

```bash
# 使用 docker compose（DSM 7.2+）
docker compose up --build -d

# 或使用 docker-compose（较旧版本）
docker-compose up --build -d
```

**首次构建时间**：约 10-15 分钟（取决于 NAS 性能和网络速度）

#### 7. 查看服务状态

```bash
# 查看运行中的容器
docker ps

# 查看日志
docker logs medical-ocr-backend
docker logs medical-ocr-frontend
```

#### 8. 设置开机自启

容器的 `restart: unless-stopped` 配置会自动在 NAS 重启后启动服务。

---

## 方法二：使用 Container Manager 图形界面

### 优点
- ✅ 无需命令行
- ✅ 图形化管理
- ✅ 适合不熟悉命令行的用户

### 步骤

#### 第一步：构建镜像

由于群晖 Container Manager 的限制，我们需要在本地构建镜像或使用预构建镜像。

**选项 A：在 NAS 上通过 SSH 构建**

```bash
# 连接到 NAS
ssh admin@你的NAS_IP
sudo -i

# 导航到项目目录
cd /volume1/docker/medical-ocr/project/medical-ocr-system

# 构建后端镜像
cd backend
docker build -t medical-ocr-backend:latest -f ../Dockerfile.backend .

# 构建前端镜像
cd ..
docker build -t medical-ocr-frontend:latest -f Dockerfile.frontend .
```

**选项 B：使用 docker-compose 一键构建**

```bash
docker compose build
```

#### 第二步：创建容器（图形界面）

##### 1. 创建后端容器

1. 打开 **Container Manager**
2. 点击 **容器** > **新增**
3. 在 **映像** 标签页，选择 `medical-ocr-backend:latest`
4. 点击 **下一步**

**端口设置**：
- 本地端口：`8000` → 容器端口：`8000`

**存储空间**：
- 添加文件夹：`/volume1/docker/medical-ocr/uploads` → `/app/uploads`
- 添加文件夹：`/volume1/docker/medical-ocr/db` → `/app`

**环境变量**：
- `DATABASE_URL` = `sqlite:///./medical_records.db`
- `USE_GPU` = `false`

**资源限制**（可选但推荐）：
- CPU 限制：2 核心
- 内存限制：2048 MB

**重启策略**：选择 **除非停止否则一律重新启动**

5. 点击 **应用** 创建容器

##### 2. 创建前端容器

重复上述步骤，选择 `medical-ocr-frontend:latest`：

**端口设置**：
- 本地端口：`8080` → 容器端口：`80`

**资源限制**：
- CPU 限制：0.5 核心
- 内存限制：256 MB

**重启策略**：选择 **除非停止否则一律重新启动**

#### 第三步：启动容器

1. 在容器列表中，先启动 **backend** 容器
2. 等待后端启动完成（约 30 秒）
3. 再启动 **frontend** 容器

---

## 访问应用

### 本地访问

- **前端界面**：`http://NAS_IP:8080`
- **后端 API**：`http://NAS_IP:8000/docs`

例如：
- 如果你的 NAS IP 是 `192.168.1.100`
- 前端地址：`http://192.168.1.100:8080`

### 使用反向代理（可选，推荐）

群晖支持使用反向代理提供更友好的访问地址。

#### 设置步骤

1. 打开 **控制面板** > **登录门户** > **高级** > **反向代理服务器**
2. 点击 **新增**

**前端反向代理配置**：
- 描述：医疗记录系统
- 来源：
  - 协议：HTTP
  - 主机名：留空或填写域名
  - 端口：80（或其他未占用端口）
- 目标：
  - 协议：HTTP
  - 主机名：localhost
  - 端口：8080

3. 点击 **保存**

现在可以通过 `http://NAS_IP` 访问应用（如果使用 80 端口）

**后端 API 反向代理**（可选）：
- 来源端口：8001
- 目标端口：8000

---

## 日常管理

### 通过 Container Manager 管理

#### 查看容器状态
1. 打开 **Container Manager**
2. 点击 **容器**
3. 查看运行状态

#### 查看日志
1. 选择容器
2. 点击 **详细信息**
3. 切换到 **日志** 标签

#### 停止/启动容器
1. 勾选容器
2. 点击 **操作** > **停止/启动**

### 通过 SSH 管理

```bash
# 查看日志
docker logs -f medical-ocr-backend
docker logs -f medical-ocr-frontend

# 重启服务
docker restart medical-ocr-backend
docker restart medical-ocr-frontend

# 停止服务
docker compose down

# 启动服务
docker compose up -d

# 更新服务
docker compose down
docker compose up --build -d
```

### 数据备份

#### 方法 1：通过 Hyper Backup

1. 安装 **Hyper Backup** 套件
2. 创建备份任务
3. 选择 `/volume1/docker/medical-ocr/uploads` 和 `/volume1/docker/medical-ocr/db`

#### 方法 2：手动备份

```bash
# 通过 SSH
cd /volume1/docker/medical-ocr
tar -czf backup-$(date +%Y%m%d).tar.gz uploads/ db/

# 将备份文件下载到电脑
```

#### 方法 3：通过 File Station

1. 打开 File Station
2. 导航到 `/volume1/docker/medical-ocr/`
3. 右键 `uploads` 和 `db` 文件夹
4. 选择 **压缩** > **创建存档**
5. 下载压缩包

---

## 性能优化

### 1. 调整资源限制

编辑 `docker-compose.yml`，根据你的 NAS 性能调整：

```yaml
# 对于低配 NAS（2核4G）
deploy:
  resources:
    limits:
      cpus: '1.0'
      memory: 1G

# 对于高配 NAS（4核8G+）
deploy:
  resources:
    limits:
      cpus: '3.0'
      memory: 3G
```

### 2. 使用 SSD 缓存（如果有）

1. 打开 **存储管理员**
2. 设置 SSD 缓存
3. 将项目目录添加到缓存

### 3. 优化数据库

```bash
# 定期优化 SQLite 数据库
sqlite3 /volume1/docker/medical-ocr/db/medical_records.db "VACUUM;"
```

### 4. 清理旧数据

定期删除不需要的医疗记录和图片，释放存储空间。

---

## 故障排除

### 问题 1: 无法访问前端

**检查步骤**：

1. 确认容器正在运行
   ```bash
   docker ps | grep medical-ocr
   ```

2. 检查防火墙规则
   - 控制面板 > 安全性 > 防火墙
   - 确保 8080 和 8000 端口已开放

3. 查看前端日志
   ```bash
   docker logs medical-ocr-frontend
   ```

### 问题 2: OCR 识别慢

**原因**：NAS CPU 性能有限

**解决方案**：
- 使用更清晰的图片
- 升级 NAS 硬件
- 考虑使用外部 OCR API

### 问题 3: 内存不足

**症状**：容器频繁重启

**解决方案**：

1. 降低资源限制
2. 关闭其他不必要的服务
3. 升级 NAS 内存

### 问题 4: 权限问题

**症状**：无法保存文件或数据库

**解决方案**：

```bash
# 修复权限
sudo chown -R 1000:1000 /volume1/docker/medical-ocr/uploads
sudo chown -R 1000:1000 /volume1/docker/medical-ocr/db
sudo chmod -R 755 /volume1/docker/medical-ocr
```

### 问题 5: Docker 构建失败

**原因**：网络问题或镜像源慢

**解决方案**：

配置 Docker 镜像加速：

1. 编辑 Docker 配置
   ```bash
   sudo vim /var/packages/ContainerManager/etc/dockerd.json
   ```

2. 添加镜像源：
   ```json
   {
     "registry-mirrors": [
       "https://docker.mirrors.ustc.edu.cn",
       "https://registry.docker-cn.com"
     ]
   }
   ```

3. 重启 Container Manager

---

## 外网访问（可选）

### 使用 QuickConnect

1. 启用 QuickConnect
2. 设置反向代理
3. 通过 QuickConnect 地址访问

### 使用 DDNS + 端口转发

1. 设置 DDNS（控制面板 > 外部访问 > DDNS）
2. 配置路由器端口转发
   - 外部端口 8080 → NAS IP:8080
3. 通过域名访问

> [!WARNING]
> 外网访问需要注意安全问题，建议：
> - 使用 HTTPS
> - 添加认证机制
> - 使用 VPN 访问

---

## 更新应用

### 更新步骤

```bash
# SSH 连接到 NAS
ssh admin@你的NAS_IP
sudo -i

# 进入项目目录
cd /volume1/docker/medical-ocr/project/medical-ocr-system

# 拉取最新代码（如果使用 git）
git pull

# 重新构建并启动
docker compose down
docker compose up --build -d
```

---

## 资源监控

### 使用 Resource Monitor

1. 打开 **资源监控器**
2. 查看 CPU、内存、网络使用情况
3. 监控容器资源占用

### 使用命令行

```bash
# 查看容器资源使用
docker stats

# 查看系统资源
top
```

---

## 常见问题 FAQ

**Q: 为什么使用 8080 端口而不是 80？**

A: 群晖的 DSM 默认占用 80/443 端口，使用 8080 可以避免冲突。你可以通过反向代理映射到 80 端口。

**Q: 可以在移动端访问吗？**

A: 可以！在同一局域网内，使用手机浏览器访问 `http://NAS_IP:8080` 即可。界面是响应式设计，支持移动端。

**Q: 数据存储在哪里？**

A: 所有数据存储在 `/volume1/docker/medical-ocr/` 目录下，包括上传的图片和数据库文件。

**Q: 如何设置定时备份？**

A: 使用群晖的 **Hyper Backup** 或 **任务计划** 创建定时备份任务。

**Q: 支持多用户使用吗？**

A: 当前版本不支持用户认证，所有人都可以访问和修改数据。如需多用户支持，需要二次开发。

---

## 总结

群晖 NAS 部署优势：
- ✅ 24/7 运行，随时访问
- ✅ 数据安全，定期备份
- ✅ 低功耗，适合家用
- ✅ 可外网访问（配置 QuickConnect 或 DDNS）

**推荐配置**：
- 使用 SSH 部署（方法一）最简单
- 设置反向代理提供友好访问地址
- 配置 Hyper Backup 定期备份
- 使用 QuickConnect 实现外网访问

**立即开始**：

```bash
# 连接到 NAS
ssh admin@你的NAS_IP
sudo -i

# 导航并启动
cd /volume1/docker/medical-ocr/project/medical-ocr-system
docker compose up --build -d
```

---

> [!NOTE]
> 如有问题，请查看日志：`docker logs medical-ocr-backend`
