# 文件上传指南 📤

本指南帮助你将项目文件上传到群晖 NAS。

---

## 方法一：使用 File Station（推荐，适合新手）

### 第 1 步：压缩项目文件

在你的电脑上：

1. 找到 `medical-ocr-system` 文件夹
2. 右键选择 **压缩**（Windows）或 **压缩** (macOS)
3. 得到 `medical-ocr-system.zip` 文件

### 第 2 步：上传到 NAS

1. 打开群晖 **File Station**
2. 导航到 `docker` 文件夹
   - 如果没有，点击 **新增文件夹** 创建 `docker` 文件夹
3. 进入 `docker` 文件夹
4. 点击 **上传** 按钮
5. 选择 `medical-ocr-system.zip` 上传

### 第 3 步：解压缩

1. 等待上传完成
2. 右键点击 `medical-ocr-system.zip`
3. 选择 **解压缩到此文件夹**
4. 等待解压完成

### 第 4 步：验证

确认目录结构如下：

```
/volume1/docker/
└── medical-ocr-system/
    ├── backend/
    ├── frontend/
    ├── data/
    ├── docker-compose.yml
    ├── deploy-synology.sh
    └── 其他文件...
```

---

## 方法二：使用 SCP（适合熟悉命令行的用户）

### macOS / Linux

```bash
# 进入项目父目录
cd /Users/z.W./.gemini/antigravity/scratch/

# 上传整个项目
scp -r medical-ocr-system admin@你的NAS_IP:/volume1/docker/

# 输入密码后等待上传完成
```

### Windows (使用 PowerShell 或 WinSCP)

**使用 PowerShell:**

```powershell
# 需要安装 OpenSSH Client
scp -r medical-ocr-system admin@你的NAS_IP:/volume1/docker/
```

**使用 WinSCP:**

1. 下载并安装 [WinSCP](https://winscp.net/)
2. 连接到 NAS（协议选择 SCP）
3. 在右侧窗口导航到 `/volume1/docker/`
4. 将 `medical-ocr-system` 文件夹拖拽到右侧

---

## 方法三：使用 rsync（最快，适合更新）

```bash
# 初次上传
rsync -avz --progress medical-ocr-system/ admin@你的NAS_IP:/volume1/docker/medical-ocr-system/

# 后续更新（只传输修改的文件）
rsync -avz --progress --delete medical-ocr-system/ admin@你的NAS_IP:/volume1/docker/medical-ocr-system/
```

---

## 验证上传成功

### 通过 File Station 验证

1. 打开 File Station
2. 导航到 `/volume1/docker/medical-ocr-system/`
3. 确认能看到以下文件和文件夹：
   - ✅ `backend/` 文件夹
   - ✅ `frontend/` 文件夹
   - ✅ `docker-compose.yml` 文件
   - ✅ `deploy-synology.sh` 脚本

### 通过 SSH 验证

```bash
# 连接到 NAS
ssh admin@你的NAS_IP

# 查看目录内容
ls -la /volume1/docker/medical-ocr-system/

# 应该看到项目文件列表
```

---

## 常见问题

### Q: 上传很慢怎么办？

**A:** 
- 检查网络连接
- 使用有线网络代替 Wi-Fi
- 使用 rsync 方法（支持断点续传）

### Q: 空间不足怎么办？

**A:** 
- 检查 NAS 存储空间（需要至少 10GB）
- 清理不需要的文件
- 考虑使用其他存储池（如 `/volume2/`）

### Q: 权限被拒绝？

**A:** 
```bash
# 使用管理员账号上传
# 或上传后修改权限
ssh admin@NAS_IP
sudo chown -R admin:users /volume1/docker/medical-ocr-system/
sudo chmod -R 755 /volume1/docker/medical-ocr-system/
```

### Q: 无法找到 docker 文件夹？

**A:** 
File Station 中创建：
1. 导航到 `/volume1/`
2. 点击 **新增文件夹**
3. 输入 `docker`
4. 点击 **确定**

---

## 下一步

上传完成后，继续按照 [群晖快速开始指南](QUICKSTART_SYNOLOGY.md) 进行部署：

```bash
# SSH 连接到 NAS
ssh admin@你的NAS_IP

# 切换到 root
sudo -i

# 进入项目目录
cd /volume1/docker/medical-ocr-system

# 运行部署脚本
bash deploy-synology.sh
```

---

## 目录结构参考

上传后的完整目录结构应该如下：

```
/volume1/docker/medical-ocr-system/
├── backend/
│   ├── main.py
│   ├── ocr_service.py
│   ├── database.py
│   ├── models.py
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── style.css
├── data/
│   ├── uploads/
│   └── db/
├── docker-compose.yml
├── docker-compose.synology.yml
├── Dockerfile.backend
├── Dockerfile.frontend
├── nginx.conf
├── deploy-synology.sh
├── README.md
├── QUICKSTART_SYNOLOGY.md
├── SYNOLOGY_DEPLOY.md
└── UPLOAD_GUIDE.md (本文件)
```

---

需要帮助？查看 [详细部署指南](SYNOLOGY_DEPLOY.md)
