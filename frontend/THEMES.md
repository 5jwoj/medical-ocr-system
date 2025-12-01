# 前端主题切换指南 🎨

## 📁 可用主题

我为你创建了 4 个不同风格的主题：

| 主题文件 | 风格 | 色调 | 适合场景 |
|---------|------|------|---------|
| `style.css` | **深色主题** | 深蓝紫 | 夜间使用，现代感 |
| `style-light.css` | **浅色主题** | 明亮蓝 | 日间使用，清新 |
| `style-medical.css` | **医疗主题** | 蓝绿色 | 专业医疗场景 |
| `style-warm.css` | **温暖主题** | 暖橙黄 | 舒适温馨 |

---

## 🔄 如何切换主题

### 方法 1：修改 HTML 文件（推荐）

编辑 `/volume1/docker/medical-ocr-system/frontend/index.html`

找到第 7 行：
```html
<link rel="stylesheet" href="/static/style.css">
```

改为你想要的主题：
```html
<!-- 浅色主题 -->
<link rel="stylesheet" href="/static/style-light.css">

<!-- 医疗主题 -->
<link rel="stylesheet" href="/static/style-medical.css">

<!-- 温暖主题 -->
<link rel="stylesheet" href="/static/style-warm.css">
```

然后重启容器：
```bash
docker restart medical-ocr-backend
```

### 方法 2：快速切换脚本

创建主题切换脚本：

```bash
# 在 NAS 上创建
cat > /volume1/docker/medical-ocr-system/switch-theme.sh << 'EOF'
#!/bin/bash

THEME=$1
HTML_FILE="/volume1/docker/medical-ocr-system/frontend/index.html"

case $THEME in
    dark)
        sed -i 's|style-.*\.css|style.css|g' $HTML_FILE
        echo "✅ 已切换到深色主题"
        ;;
    light)
        sed -i 's|style.*\.css|style-light.css|g' $HTML_FILE
        echo "✅ 已切换到浅色主题"
        ;;
    medical)
        sed -i 's|style.*\.css|style-medical.css|g' $HTML_FILE
        echo "✅ 已切换到医疗主题"
        ;;
    warm)
        sed -i 's|style.*\.css|style-warm.css|g' $HTML_FILE
        echo "✅ 已切换到温暖主题"
        ;;
    *)
        echo "用法: ./switch-theme.sh [dark|light|medical|warm]"
        exit 1
        ;;
esac

# 重启容器
docker restart medical-ocr-backend
echo "🔄 容器已重启"
EOF

chmod +x /volume1/docker/medical-ocr-system/switch-theme.sh
```

**使用方法**：
```bash
cd /volume1/docker/medical-ocr-system

# 切换到浅色主题
./switch-theme.sh light

# 切换到医疗主题
./switch-theme.sh medical

# 切换到温暖主题
./switch-theme.sh warm

# 切换回深色主题
./switch-theme.sh dark
```

---

## 🎨 主题预览

### 深色主题（默认）
- 🌙 **背景**：深蓝黑渐变
- 🎨 **主色**：紫蓝渐变
- ✨ **特点**：现代、酷炫、适合夜间

### 浅色主题
- ☀️ **背景**：浅蓝白渐变
- 🎨 **主色**：明亮蓝紫
- ✨ **特点**：清新、明亮、护眼

### 医疗主题
- 🏥 **背景**：蓝绿渐变
- 🎨 **主色**：青色系
- ✨ **特点**：专业、医疗感、清洁

### 温暖主题
- 🌅 **背景**：暖黄橙渐变
- 🎨 **主色**：橙黄色系
- ✨ **特点**：温馨、舒适、亲和

---

## 📤 上传主题文件

### 从电脑上传

```bash
cd /Users/z.W./.gemini/antigravity/scratch/

# 上传所有主题文件
scp medical-ocr-system/frontend/style-light.css admin@你的NAS_IP:/volume1/docker/medical-ocr-system/frontend/
scp medical-ocr-system/frontend/style-medical.css admin@你的NAS_IP:/volume1/docker/medical-ocr-system/frontend/
scp medical-ocr-system/frontend/style-warm.css admin@你的NAS_IP:/volume1/docker/medical-ocr-system/frontend/
```

### 或使用 File Station

1. 打开 File Station
2. 导航到 `/volume1/docker/medical-ocr-system/frontend/`
3. 上传 3 个新主题文件

---

## 🎯 **自定义主题**

如果你想创建自己的主题：

1. 复制任意主题文件：
   ```bash
   cp style-light.css style-custom.css
   ```

2. 编辑颜色变量（开头的 `:root` 部分）：
   ```css
   :root {
       --primary-color: #你的颜色;
       --bg-primary: #你的背景色;
       /* ... */
   }
   ```

3. 在 HTML 中引用：
   ```html
   <link rel="stylesheet" href="/static/style-custom.css">
   ```

---

## ✨ **效果立即生效**

由于使用了卷挂载，修改 CSS 文件后只需：
```bash
docker restart medical-ocr-backend
```

或者直接刷新浏览器（按 Ctrl+F5 强制刷新缓存）！

---

**享受你的个性化医疗记录系统吧！** 🎉
