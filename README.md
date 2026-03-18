# GLM-OCR Web服务

基于智谱AI GLM-OCR模型的OCR文字识别Web服务，支持本地部署和Web界面操作。

## 功能特性

- 🎯 **高精度识别**：基于GLM-OCR 0.9B参数模型
- 🖥️ **Web界面**：现代化拖拽上传界面，实时预览
- 🚀 **本地部署**：完全本地化，数据安全
- 📱 **多格式支持**：JPG、PNG、PDF
- 🔄 **批量处理**：支持多文件同时识别
- 🎨 **双格式输出**：JSON结构化数据 + Markdown格式

## 系统要求

- **操作系统**：macOS (Apple Silicon M系列芯片)
- **Python**：3.10 或更高版本
- **内存**：建议 8GB 以上
- **磁盘空间**：约 5GB（包含模型文件）

## 快速部署

### 方法一：一键部署（推荐）

```bash
# 1. 克隆项目
git clone <your-repo-url>
cd glm-ocr-demo

# 2. 运行部署脚本（首次部署）
chmod +x deploy.sh
./deploy.sh

# 3. 启动服务
./start.sh

# 4. 停止服务
./stop.sh
```

部署脚本会自动完成：
- 创建Python虚拟环境
- 安装所有依赖（包括PyTorch、MLX-VLM等）
- 检查GLM-OCR模型是否已下载

启动脚本会自动：
- 启动MLX推理服务（端口8080）
- 启动Web服务（端口8000）

### 方法二：手动部署

#### 步骤1：创建虚拟环境

```bash
python3 -m venv venv
source venv/bin/activate
```

#### 步骤2：安装依赖

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### 步骤3：启动MLX服务

在第一个终端窗口：

```bash
source venv/bin/activate
export HF_ENDPOINT=https://hf-mirror.com
mlx_vlm.server --trust-remote-code --port 8080
```

首次启动会自动下载模型（约2.2GB），请耐心等待。

#### 步骤4：启动Web服务

在第二个终端窗口：

```bash
source venv/bin/activate
python app.py
```

#### 步骤5：访问服务

打开浏览器访问：http://localhost:8000

## 使用说明

### Web界面使用

1. 打开浏览器访问 http://localhost:8000
2. 拖拽或点击上传图片文件
3. 点击"开始识别"按钮
4. 等待识别完成
5. 查看JSON或Markdown格式的识别结果

### API接口调用

#### 健康检查

```bash
curl http://localhost:8000/health
```

#### 单文件识别

```bash
curl -X POST http://localhost:8000/ocr/recognize \
  -F "files=@your_image.png"
```

#### 多文件识别

```bash
curl -X POST http://localhost:8000/ocr/recognize \
  -F "files=@image1.png" \
  -F "files=@image2.jpg"
```

#### 响应格式

```json
{
  "success": true,
  "message": "识别成功",
  "pages": [
    [
      {
        "index": 0,
        "label": "text",
        "content": "识别的文字内容",
        "bbox_2d": null
      }
    ]
  ],
  "markdown": "Markdown格式的识别结果"
}
```

## Python SDK使用

```python
from glmocr import parse

# 单个图片识别
result = parse("image.png", config_path="config.yaml")
print(result.json_result)
print(result.markdown_result)

# 多个图片识别
results = parse(["img1.png", "img2.jpg"], config_path="config.yaml")
for result in results:
    print(result.markdown_result)
```

## 项目结构

```
glm-ocr-demo/
├── venv/                 # Python虚拟环境
├── app.py                # FastAPI Web服务
├── config.yaml           # GLM-OCR配置文件
├── requirements.txt      # Python依赖列表
├── deploy.sh             # 一键部署脚本
└── README.md             # 项目文档
```

## 配置说明

`config.yaml` 主要配置项：

```yaml
pipeline:
  ocr_api:
    api_host: localhost    # MLX服务地址
    api_port: 8080         # MLX服务端口
    model: mlx-community/GLM-OCR-bf16
    
  page_loader:
    max_tokens: 8192       # 最大输出token数
    temperature: 0.01      # 温度参数（越低越准确）
    
  result_formatter:
    output_format: both    # 输出格式：json/markdown/both
```

## 常见问题

### 1. 模型下载失败

**问题**：首次启动时模型下载超时

**解决**：使用Hugging Face镜像
```bash
export HF_ENDPOINT=https://hf-mirror.com
```

### 2. 端口被占用

**问题**：8080或8000端口已被占用

**解决**：
- 修改`config.yaml`中的`api_port`
- 修改`app.py`最后一行的端口号

### 3. 内存不足

**问题**：运行时内存不足

**解决**：
- 关闭其他应用程序
- 减小`max_tokens`参数值

### 4. 识别结果包含乱码

**问题**：识别结果中有空字符或乱码

**解决**：已在代码中自动清理，如仍有问题请提交issue

## 性能优化

- **首次推理较慢**：MLX需要编译Metal着色器，后续推理会显著加快
- **批量处理**：建议一次处理不超过10张图片
- **图片大小**：建议图片分辨率在2000x2000像素以内

## 技术栈

- **GLM-OCR**：智谱AI开源OCR模型
- **MLX-VLM**：Apple Silicon优化的视觉语言模型框架
- **FastAPI**：现代高性能Web框架
- **Metal GPU**：Apple GPU加速

## 许可证

- GLM-OCR模型：MIT License
- 本项目代码：Apache License 2.0

## 参考资源

- [GLM-OCR GitHub](https://github.com/zai-org/GLM-OCR)
- [GLM-OCR技术报告](https://arxiv.org/abs/2603.10910)
- [MLX-VLM](https://github.com/Blaizzy/mlx-vlm)

## 更新日志

### v1.0.0 (2026-03-18)
- ✅ 完成MLX本地部署
- ✅ 实现FastAPI Web服务
- ✅ 创建现代化Web界面
- ✅ 优化识别准确度
- ✅ 简化部署流程
- ✅ 添加一键部署脚本

---

**如有问题或建议，欢迎提交Issue！**
