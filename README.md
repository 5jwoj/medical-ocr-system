# Medical OCR System - 医疗记录 OCR 识别系统 🏥

基于 PaddleOCR 的智能医疗记录识别与管理系统，支持自动识别医疗记录照片中的日期、病证、用药等信息。

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![Vue](https://img.shields.io/badge/Vue-3.3+-brightgreen.svg)](https://vuejs.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## ✨ 功能特点

- 🔍 **智能 OCR 识别** - 基于 PaddleOCR 自动识别中文医疗记录
- 📅 **信息提取** - 自动提取日期、病证、用药等关键信息
- ✏️ **手动修正** - 支持查看和修改识别结果
- 📊 **数据统计** - 可视化展示医疗记录统计数据
- 🎨 **多主题切换** - 4 种精美主题（深色/浅色/医疗/温暖）
- 📱 **响应式设计** - 完美支持桌面和移动设备
- 🐳 **Docker 部署** - 一键部署，开箱即用
- 💾 **数据持久化** - SQLite 数据库 + 文件存储

## 📸 界面预览

- 深色主题 - 现代简约
- 浅色主题 - 清新明亮
- 医疗主题 - 专业蓝绿
- 温暖主题 - 舒适温馨

## 🚀 快速开始

### 群晖 NAS 用户

> [!IMPORTANT]
> **群晖 NAS 用户**：
> - 📖 查看 [群晖快速开始指南](QUICKSTART_SYNOLOGY.md) - 3 步完成部署
> - 📚 详细说明 [群晖 NAS 部署指南](SYNOLOGY_DEPLOY.md)

### 标准 Docker 部署

#### 前置要求

- Docker >= 20.10
- Docker Compose >= 2.0
- 至少 4GB 可用内存
- 至少 10GB 可用磁盘空间

#### 安装步骤

```bash
# 1. 克隆项目
git clone https://github.com/你的用户名/medical-ocr-system.git
cd medical-ocr-system

# 2. 复制环境变量配置
cp .env.example .env

# 3. 创建数据目录
mkdir -p data/uploads data/db

# 4. 构建并启动
docker build -t medical-ocr-backend:latest -f Dockerfile.backend .
docker run -d \
  --name medical-ocr-backend \
  -p 8000:8000 \
  -v $(pwd)/data:/app/data \
  --restart unless-stopped \
  medical-ocr-backend:latest

# 5. 访问应用
# 打开浏览器访问 http://localhost:8000
```

## 📖 使用说明

### 1. 上传医疗记录

1. 点击「上传识别」标签
2. 拖拽或选择医疗记录照片
3. 点击「开始识别」
4. 查看识别结果并修改
5. 点击「保存修改」

### 2. 管理记录

- 在「记录列表」中查看所有记录
- 支持按日期筛选
- 可编辑和删除记录

### 3. 查看统计

- 在「数据统计」中查看：
  - 总记录数
  - 日期范围
  - 病证分布图表
  - 最近记录

### 4. 切换主题

- 点击右上角 🎨 图标
- 选择你喜欢的主题
- 自动保存选择

## 🏗️ 技术架构

### 后端

- **框架**: FastAPI 0.104+
- **OCR 引擎**: PaddleOCR 2.8+
- **数据库**: SQLite + SQLAlchemy
- **图像处理**: Pillow
- **Python**: 3.9+

### 前端

- **框架**: Vue 3.3+
- **UI 组件**: Element Plus 2.4+
- **图表**: Chart.js 4.4+
- **样式**: 原生 CSS + 渐变设计

### 部署

- **容器化**: Docker + Docker Compose
- **反向代理**: Nginx (可选)
- **数据持久化**: Volume 挂载

## 📁 项目结构

```
medical-ocr-system/
├── backend/                 # 后端代码
│   ├── main.py             # FastAPI 主应用
│   ├── ocr_service.py      # OCR 服务
│   ├── database.py         # 数据库模型
│   ├── models.py           # Pydantic 模型
│   └── requirements.txt    # Python 依赖
├── frontend/               # 前端代码
│   ├── index.html          # 主页面
│   ├── app.js              # Vue 应用
│   ├── style.css           # 深色主题
│   ├── style-light.css     # 浅色主题
│   ├── style-medical.css   # 医疗主题
│   ├── style-warm.css      # 温暖主题
│   └── theme-switcher.css  # 主题切换器
├── data/                   # 数据目录
│   ├── uploads/            # 上传的图片
│   └── db/                 # 数据库文件
├── Dockerfile.backend      # 后端 Docker 配置
├── docker-compose.yml      # Docker Compose 配置
├── README.md               # 项目说明
├── QUICKSTART_SYNOLOGY.md  # 群晖快速开始
└── SYNOLOGY_DEPLOY.md      # 群晖详细部署指南
```

## 🔧 开发模式

使用卷挂载开发，修改代码后只需重启容器：

```bash
docker run -d \
  --name medical-ocr-backend \
  -p 8000:8000 \
  -v $(pwd)/backend:/app \
  -v $(pwd)/frontend:/app/static \
  -v $(pwd)/data:/app/data \
  medical-ocr-backend:latest

# 修改代码后重启
docker restart medical-ocr-backend
```

## 📊 API 文档

启动后访问：
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### 主要接口

- `POST /api/upload` - 上传图片并识别
- `GET /api/records` - 获取记录列表
- `GET /api/records/{id}` - 获取单条记录
- `PUT /api/records/{id}` - 更新记录
- `DELETE /api/records/{id}` - 删除记录
- `GET /api/statistics` - 获取统计数据
- `GET /api/images/{filename}` - 获取图片

## 🛠️ 故障排除

详见 [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

常见问题：
- PaddleOCR 初始化慢 → 首次启动需下载模型
- 识别准确度低 → 上传清晰图片
- 端口冲突 → 修改 docker-compose.yml 中的端口

## 💾 数据备份

重要数据位置：
- 数据库: `data/medical_records.db`
- 图片: `data/uploads/`

备份命令：
```bash
tar -czf backup-$(date +%Y%m%d).tar.gz data/
```

## 📝 更新日志

### v1.0.0 (2025-12-02)
- ✅ 基础 OCR 识别功能
- ✅ 医疗记录管理
- ✅ 数据统计可视化
- ✅ 4 种主题支持
- ✅ 群晖 NAS 优化
- ✅ Docker 容器化部署

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。

## 👨‍💻 作者

Your Name - [@your_github](https://github.com/your_username)

## 🙏 致谢

- [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) - OCR 引擎
- [FastAPI](https://fastapi.tiangolo.com/) - Web 框架
- [Vue.js](https://vuejs.org/) - 前端框架
- [Element Plus](https://element-plus.org/) - UI 组件库

---

⭐ 如果这个项目对你有帮助，请给个 Star！
