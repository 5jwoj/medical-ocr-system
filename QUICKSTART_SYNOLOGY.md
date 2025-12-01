# 群晖 NAS 快速开始 🚀

> 这是为群晖 NAS 用户准备的快速开始指南，3 步完成部署！

## 📋 准备工作

1. ✅ 确保已安装 **Container Manager** 套件
2. ✅ 确保 NAS 至少有 **4GB** 可用内存
3. ✅ 确保有至少 **10GB** 可用存储空间

---

## 🚀 快速部署（3 步）

### 第 1 步：上传项目文件

> [!TIP]
> 详细上传说明请查看 [文件上传指南](UPLOAD_GUIDE.md)

**方法 A：使用 File Station（推荐）**

1. 打开 **File Station**
2. 导航到 `docker` 文件夹（没有则创建）
3. 上传 `medical-ocr-system` 文件夹（可先压缩后上传再解压）

最终路径：`/volume1/docker/medical-ocr-system/`

**方法 B：使用命令行**

```bash
# 在你的电脑上（macOS/Linux）
cd /Users/z.W./.gemini/antigravity/scratch/
scp -r medical-ocr-system admin@你的NAS_IP:/volume1/docker/

# 验证上传
ssh admin@你的NAS_IP
ls -la /volume1/docker/medical-ocr-system/
```

### 第 2 步：SSH 连接部署

```bash
# 1. 连接到 NAS
ssh admin@你的NAS_IP

# 2. 切换到 root
sudo -i

# 3. 进入项目目录（根据你实际上传的路径）
cd /volume1/docker/medical-ocr-system

# 4. 运行一键部署脚本
bash deploy-synology.sh
```

> [!NOTE]
> 脚本会自动检测项目路径，只要在项目目录下运行即可。

### 第 3 步：访问应用

部署完成后，在浏览器访问：

```
http://你的NAS_IP:8080
```

例如：`http://192.168.1.100:8080`

> [!WARNING]
> 如果遇到错误，请查看 [故障排除指南](TROUBLESHOOTING.md)

---

## 🎯 使用示例

### 上传医疗记录

1. 点击 **上传识别** 标签
2. 拖拽或点击上传医疗记录照片
3. 点击 **🚀 开始识别**
4. 查看识别结果并修改
5. 点击 **💾 保存修改**

### 查看记录

1. 点击 **记录列表** 标签
2. 查看所有医疗记录
3. 使用日期筛选
4. 点击 **✏️ 编辑** 修改记录

### 查看统计

1. 点击 **数据统计** 标签
2. 查看统计数据和图表

---

## 📱 移动端访问

在手机浏览器中输入：

```
http://NAS的IP:8080
```

界面自动适配移动端！

---

## 🛠️ 日常管理

### 查看服务状态

```bash
ssh admin@NAS_IP
sudo docker ps | grep medical-ocr
```

### 查看日志

```bash
sudo docker logs -f medical-ocr-backend
```

### 重启服务

```bash
cd /volume1/docker/medical-ocr/medical-ocr-system
sudo docker compose restart
```

### 停止服务

```bash
sudo docker compose down
```

### 启动服务

```bash
sudo docker compose up -d
```

---

## 💾 数据备份

### 自动备份（推荐）

1. 安装 **Hyper Backup** 套件
2. 创建备份任务
3. 添加路径：
   - `/volume1/docker/medical-ocr/medical-ocr-system/data/uploads`
   - `/volume1/docker/medical-ocr/medical-ocr-system/data/db`

### 手动备份

通过 **File Station** 右键压缩：
- `data/uploads` 文件夹
- `data/db` 文件夹

下载压缩包保存到电脑。

---

## 🌐 外网访问（可选）

### 使用 QuickConnect

1. 启用 QuickConnect
2. 配置反向代理（见详细文档）
3. 通过 QuickConnect 地址访问

### 使用反向代理

1. 打开 **控制面板** > **登录门户** > **高级** > **反向代理服务器**
2. 新增规则：
   - 来源协议：HTTP
   - 来源端口：80（或其他未占用端口）
   - 目标协议：HTTP
   - 目标主机：localhost
   - 目标端口：8080

---

## ❓ 常见问题

**Q: 无法访问应用？**

A: 检查防火墙设置，确保 8080 端口已开放。

**Q: OCR 识别很慢？**

A: 这是正常的，NAS CPU 性能有限。建议上传清晰图片，减少识别难度。

**Q: 如何更新应用？**

A: 上传新版本文件，然后执行：
```bash
cd /volume1/docker/medical-ocr/medical-ocr-system
sudo docker compose down
sudo docker compose up --build -d
```

**Q: 数据存储在哪里？**

A: 存储在 `data/uploads` 和 `data/db` 目录。

---

## 📚 详细文档

- 完整部署指南：[SYNOLOGY_DEPLOY.md](SYNOLOGY_DEPLOY.md)
- 使用演练：[walkthrough.md](walkthrough.md)
- 项目说明：[README.md](README.md)

---

## ⚠️ 注意事项

1. **首次构建需要 10-15 分钟**，请耐心等待
2. **建议定期备份数据**，防止意外丢失
3. **外网访问需要注意安全**，建议使用 VPN
4. **医疗记录属于隐私数据**，请妥善保管

---

## 🎉 完成！

现在你可以开始使用医疗记录 OCR 识别系统了！

有任何问题，请查看 [SYNOLOGY_DEPLOY.md](SYNOLOGY_DEPLOY.md) 详细文档。
