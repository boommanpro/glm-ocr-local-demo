from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
import os
import tempfile
import shutil
from pathlib import Path
from glmocr import parse
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="GLM-OCR Web Service",
    description="基于GLM-OCR的OCR文字识别Web服务",
    version="1.0.0"
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")

class OCRResult(BaseModel):
    success: bool
    message: str
    pages: Optional[List[List[dict]]] = None
    markdown: Optional[str] = None

@app.get("/", response_class=HTMLResponse)
async def root():
    html_content = """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>GLM-OCR 文字识别服务</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                overflow: hidden;
            }
            .header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 40px;
                text-align: center;
            }
            .header h1 {
                font-size: 2.5em;
                margin-bottom: 10px;
            }
            .header p {
                font-size: 1.1em;
                opacity: 0.9;
            }
            .content {
                padding: 40px;
            }
            .upload-area {
                border: 3px dashed #667eea;
                border-radius: 15px;
                padding: 60px;
                text-align: center;
                background: #f8f9ff;
                cursor: pointer;
                transition: all 0.3s;
                margin-bottom: 30px;
            }
            .upload-area:hover {
                border-color: #764ba2;
                background: #f0f2ff;
            }
            .upload-area.dragover {
                border-color: #764ba2;
                background: #e8ebff;
            }
            .upload-icon {
                font-size: 4em;
                margin-bottom: 20px;
            }
            .upload-text {
                font-size: 1.2em;
                color: #666;
                margin-bottom: 10px;
            }
            .upload-hint {
                font-size: 0.9em;
                color: #999;
            }
            #fileInput {
                display: none;
            }
            .btn {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                padding: 15px 40px;
                font-size: 1.1em;
                border-radius: 30px;
                cursor: pointer;
                transition: all 0.3s;
                margin: 10px;
            }
            .btn:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4);
            }
            .btn:disabled {
                opacity: 0.5;
                cursor: not-allowed;
                transform: none;
            }
            .preview-area {
                display: none;
                margin-bottom: 30px;
            }
            .preview-area.active {
                display: block;
            }
            .preview-grid {
                display: grid;
                grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
                gap: 15px;
                margin-bottom: 20px;
            }
            .preview-item {
                position: relative;
                border-radius: 10px;
                overflow: hidden;
                box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            }
            .preview-item img {
                width: 100%;
                height: 150px;
                object-fit: cover;
            }
            .preview-item .remove-btn {
                position: absolute;
                top: 5px;
                right: 5px;
                background: rgba(255,0,0,0.8);
                color: white;
                border: none;
                border-radius: 50%;
                width: 25px;
                height: 25px;
                cursor: pointer;
                font-size: 14px;
            }
            .result-area {
                display: none;
                margin-top: 30px;
            }
            .result-area.active {
                display: block;
            }
            .result-tabs {
                display: flex;
                border-bottom: 2px solid #eee;
                margin-bottom: 20px;
            }
            .tab-btn {
                padding: 15px 30px;
                background: none;
                border: none;
                font-size: 1em;
                cursor: pointer;
                color: #666;
                border-bottom: 3px solid transparent;
                transition: all 0.3s;
            }
            .tab-btn.active {
                color: #667eea;
                border-bottom-color: #667eea;
            }
            .tab-content {
                display: none;
            }
            .tab-content.active {
                display: block;
            }
            .result-box {
                background: #f8f9ff;
                border-radius: 10px;
                padding: 20px;
                max-height: 500px;
                overflow-y: auto;
            }
            .result-box pre {
                white-space: pre-wrap;
                word-wrap: break-word;
                font-family: 'Courier New', monospace;
                font-size: 0.9em;
                line-height: 1.6;
            }
            .loading {
                display: none;
                text-align: center;
                padding: 40px;
            }
            .loading.active {
                display: block;
            }
            .spinner {
                border: 4px solid #f3f3f3;
                border-top: 4px solid #667eea;
                border-radius: 50%;
                width: 50px;
                height: 50px;
                animation: spin 1s linear infinite;
                margin: 0 auto 20px;
            }
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
            .status-message {
                text-align: center;
                padding: 15px;
                border-radius: 10px;
                margin-top: 20px;
                display: none;
            }
            .status-message.success {
                background: #d4edda;
                color: #155724;
                display: block;
            }
            .status-message.error {
                background: #f8d7da;
                color: #721c24;
                display: block;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>GLM-OCR 文字识别服务</h1>
                <p>基于智谱AI GLM-OCR模型的强大OCR识别能力</p>
            </div>
            
            <div class="content">
                <div class="upload-area" id="uploadArea">
                    <div class="upload-icon">📁</div>
                    <div class="upload-text">点击或拖拽图片到此处上传</div>
                    <div class="upload-hint">支持 JPG, PNG, PDF 格式，可多选</div>
                    <input type="file" id="fileInput" multiple accept="image/*,.pdf">
                </div>
                
                <div class="preview-area" id="previewArea">
                    <div class="preview-grid" id="previewGrid"></div>
                    <div style="text-align: center;">
                        <button class="btn" id="clearBtn">清空文件</button>
                        <button class="btn" id="uploadBtn">开始识别</button>
                    </div>
                </div>
                
                <div class="loading" id="loadingArea">
                    <div class="spinner"></div>
                    <p>正在识别中，请稍候...</p>
                </div>
                
                <div class="status-message" id="statusMessage"></div>
                
                <div class="result-area" id="resultArea">
                    <div class="result-tabs">
                        <button class="tab-btn active" data-tab="json">JSON结果</button>
                        <button class="tab-btn" data-tab="markdown">Markdown结果</button>
                    </div>
                    
                    <div class="tab-content active" id="jsonTab">
                        <div class="result-box">
                            <pre id="jsonResult"></pre>
                        </div>
                    </div>
                    
                    <div class="tab-content" id="markdownTab">
                        <div class="result-box">
                            <pre id="markdownResult"></pre>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <script>
            const uploadArea = document.getElementById('uploadArea');
            const fileInput = document.getElementById('fileInput');
            const previewArea = document.getElementById('previewArea');
            const previewGrid = document.getElementById('previewGrid');
            const clearBtn = document.getElementById('clearBtn');
            const uploadBtn = document.getElementById('uploadBtn');
            const loadingArea = document.getElementById('loadingArea');
            const statusMessage = document.getElementById('statusMessage');
            const resultArea = document.getElementById('resultArea');
            const jsonResult = document.getElementById('jsonResult');
            const markdownResult = document.getElementById('markdownResult');
            
            let selectedFiles = [];
            
            uploadArea.addEventListener('click', () => fileInput.click());
            
            uploadArea.addEventListener('dragover', (e) => {
                e.preventDefault();
                uploadArea.classList.add('dragover');
            });
            
            uploadArea.addEventListener('dragleave', () => {
                uploadArea.classList.remove('dragover');
            });
            
            uploadArea.addEventListener('drop', (e) => {
                e.preventDefault();
                uploadArea.classList.remove('dragover');
                handleFiles(e.dataTransfer.files);
            });
            
            fileInput.addEventListener('change', (e) => {
                handleFiles(e.target.files);
            });
            
            function handleFiles(files) {
                selectedFiles = Array.from(files);
                previewGrid.innerHTML = '';
                
                selectedFiles.forEach((file, index) => {
                    const reader = new FileReader();
                    reader.onload = (e) => {
                        const item = document.createElement('div');
                        item.className = 'preview-item';
                        item.innerHTML = `
                            <img src="${e.target.result}" alt="${file.name}">
                            <button class="remove-btn" data-index="${index}">×</button>
                        `;
                        previewGrid.appendChild(item);
                    };
                    reader.readAsDataURL(file);
                });
                
                previewArea.classList.add('active');
            }
            
            previewGrid.addEventListener('click', (e) => {
                if (e.target.classList.contains('remove-btn')) {
                    const index = parseInt(e.target.dataset.index);
                    selectedFiles.splice(index, 1);
                    handleFiles(selectedFiles);
                    if (selectedFiles.length === 0) {
                        previewArea.classList.remove('active');
                    }
                }
            });
            
            clearBtn.addEventListener('click', () => {
                selectedFiles = [];
                previewArea.classList.remove('active');
                resultArea.classList.remove('active');
                statusMessage.className = 'status-message';
                fileInput.value = '';
            });
            
            uploadBtn.addEventListener('click', async () => {
                if (selectedFiles.length === 0) {
                    showStatus('请选择至少一个文件', 'error');
                    return;
                }
                
                const formData = new FormData();
                selectedFiles.forEach(file => {
                    formData.append('files', file);
                });
                
                loadingArea.classList.add('active');
                resultArea.classList.remove('active');
                statusMessage.className = 'status-message';
                uploadBtn.disabled = true;
                
                try {
                    const response = await fetch('/ocr/recognize', {
                        method: 'POST',
                        body: formData
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        jsonResult.textContent = JSON.stringify(data.pages, null, 2);
                        markdownResult.textContent = data.markdown || '无Markdown结果';
                        resultArea.classList.add('active');
                        showStatus('识别成功！', 'success');
                    } else {
                        showStatus('识别失败: ' + data.message, 'error');
                    }
                } catch (error) {
                    showStatus('请求失败: ' + error.message, 'error');
                } finally {
                    loadingArea.classList.remove('active');
                    uploadBtn.disabled = false;
                }
            });
            
            document.querySelectorAll('.tab-btn').forEach(btn => {
                btn.addEventListener('click', () => {
                    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
                    document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
                    
                    btn.classList.add('active');
                    document.getElementById(btn.dataset.tab + 'Tab').classList.add('active');
                });
            });
            
            function showStatus(message, type) {
                statusMessage.textContent = message;
                statusMessage.className = 'status-message ' + type;
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

def clean_text(text: str) -> str:
    """清理文本中的空字符和多余空白"""
    if not text:
        return text
    # 移除空字符
    text = text.replace('\x00', '')
    # 移除多余的连续空格和换行
    import re
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' {2,}', ' ', text)
    return text.strip()

def clean_json_result(pages: List) -> List:
    """清理JSON结果中的空字符"""
    if not pages:
        return pages
    
    cleaned_pages = []
    for page in pages:
        cleaned_page = []
        for block in page:
            cleaned_block = block.copy()
            if 'content' in cleaned_block:
                cleaned_block['content'] = clean_text(cleaned_block['content'])
            cleaned_page.append(cleaned_block)
        cleaned_pages.append(cleaned_page)
    
    return cleaned_pages

@app.post("/ocr/recognize", response_model=OCRResult)
async def recognize_text(files: List[UploadFile] = File(...)):
    try:
        if not files:
            raise HTTPException(status_code=400, detail="没有上传文件")
        
        temp_files = []
        for file in files:
            if file.content_type not in ["image/jpeg", "image/png", "image/jpg", "application/pdf"]:
                raise HTTPException(status_code=400, detail=f"不支持的文件格式: {file.content_type}")
            
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix)
            shutil.copyfileobj(file.file, temp_file)
            temp_file.close()
            temp_files.append(temp_file.name)
        
        try:
            logger.info(f"开始识别 {len(temp_files)} 个文件")
            results = parse(temp_files, config_path="config.yaml")
            
            all_pages = []
            all_markdown = []
            
            if isinstance(results, list):
                for result in results:
                    if hasattr(result, 'json_result') and result.json_result:
                        all_pages.extend(result.json_result)
                    if hasattr(result, 'markdown_result') and result.markdown_result:
                        all_markdown.append(result.markdown_result)
            else:
                if hasattr(results, 'json_result') and results.json_result:
                    all_pages = results.json_result
                if hasattr(results, 'markdown_result') and results.markdown_result:
                    all_markdown = [results.markdown_result]
            
            # 清理结果中的空字符
            all_pages = clean_json_result(all_pages)
            markdown_text = "\n\n---\n\n".join([clean_text(md) for md in all_markdown]) if all_markdown else ""
            
            logger.info(f"识别完成，共 {len(all_pages)} 页")
            
            return OCRResult(
                success=True,
                message="识别成功",
                pages=all_pages,
                markdown=markdown_text
            )
            
        finally:
            for temp_file in temp_files:
                try:
                    os.unlink(temp_file)
                except Exception as e:
                    logger.error(f"删除临时文件失败: {e}")
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"识别失败: {str(e)}", exc_info=True)
        return OCRResult(
            success=False,
            message=f"识别失败: {str(e)}"
        )

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "GLM-OCR Web Service"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
