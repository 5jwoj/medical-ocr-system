from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
import os
import shutil
from pathlib import Path
import logging

from database import get_db, init_db, MedicalRecordDB
from models import (
    MedicalRecord, MedicalRecordCreate, MedicalRecordUpdate,
    UploadResponse, StatisticsResponse
)
from ocr_service import OCRService

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建 FastAPI 应用
app = FastAPI(
    title="医疗记录 OCR 识别系统",
    description="自动识别医疗记录照片中的日期、病证、用药等信息",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 创建上传目录
UPLOAD_DIR = Path("/app/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# 创建前端静态文件目录
STATIC_DIR = Path("/app/static")

# 初始化 OCR 服务
ocr_service = OCRService()

# 挂载静态文件（前端文件）
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.on_event("startup")
async def startup_event():
    """应用启动时初始化数据库"""
    logger.info("初始化数据库...")
    init_db()
    logger.info("应用启动完成")


@app.get("/")
async def root():
    """根路径 - 返回前端页面"""
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    else:
        return {"message": "医疗记录 OCR 识别系统 API", "version": "1.0.0"}


@app.post("/api/upload", response_model=UploadResponse)
async def upload_image(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    上传医疗记录图片并进行 OCR 识别
    
    Args:
        file: 上传的图片文件
        db: 数据库会话
        
    Returns:
        上传响应，包含识别结果
    """
    try:
        # 验证文件类型
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="只支持图片文件")
        
        # 保存文件
        file_extension = file.filename.split(".")[-1]
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}.{file_extension}"
        file_path = UPLOAD_DIR / filename
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"文件已保存: {file_path}")
        
        # OCR 识别
        ocr_result = ocr_service.analyze_image(str(file_path))
        
        # 保存到数据库
        db_record = MedicalRecordDB(
            date=ocr_result["date"],
            diagnosis=ocr_result["diagnosis"],
            medication=ocr_result["medication"],
            raw_text=ocr_result["raw_text"],
            image_path=str(filename)
        )
        db.add(db_record)
        db.commit()
        db.refresh(db_record)
        
        logger.info(f"记录已保存到数据库，ID: {db_record.id}")
        
        return UploadResponse(
            success=True,
            message="上传成功",
            record=MedicalRecord.model_validate(db_record)
        )
        
    except Exception as e:
        logger.error(f"上传失败: {e}")
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")


@app.get("/api/records", response_model=List[MedicalRecord])
async def get_records(
    skip: int = Query(0, ge=0, description="跳过的记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回的记录数"),
    date_from: Optional[str] = Query(None, description="开始日期 (YYYY-MM-DD)"),
    date_to: Optional[str] = Query(None, description="结束日期 (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """
    获取医疗记录列表
    
    Args:
        skip: 跳过的记录数
        limit: 返回的记录数
        date_from: 开始日期
        date_to: 结束日期
        db: 数据库会话
        
    Returns:
        医疗记录列表
    """
    query = db.query(MedicalRecordDB)
    
    # 日期过滤
    if date_from:
        query = query.filter(MedicalRecordDB.date >= date_from)
    if date_to:
        query = query.filter(MedicalRecordDB.date <= date_to)
    
    # 按创建时间倒序排列
    query = query.order_by(MedicalRecordDB.created_at.desc())
    
    records = query.offset(skip).limit(limit).all()
    return [MedicalRecord.model_validate(record) for record in records]


@app.get("/api/records/{record_id}", response_model=MedicalRecord)
async def get_record(record_id: int, db: Session = Depends(get_db)):
    """
    获取单条医疗记录
    
    Args:
        record_id: 记录 ID
        db: 数据库会话
        
    Returns:
        医疗记录
    """
    record = db.query(MedicalRecordDB).filter(MedicalRecordDB.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    return MedicalRecord.model_validate(record)


@app.put("/api/records/{record_id}", response_model=MedicalRecord)
async def update_record(
    record_id: int,
    update_data: MedicalRecordUpdate,
    db: Session = Depends(get_db)
):
    """
    更新医疗记录
    
    Args:
        record_id: 记录 ID
        update_data: 更新数据
        db: 数据库会话
        
    Returns:
        更新后的医疗记录
    """
    record = db.query(MedicalRecordDB).filter(MedicalRecordDB.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    # 更新字段
    update_dict = update_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(record, key, value)
    
    db.commit()
    db.refresh(record)
    
    logger.info(f"记录已更新，ID: {record_id}")
    return MedicalRecord.model_validate(record)


@app.delete("/api/records/{record_id}")
async def delete_record(record_id: int, db: Session = Depends(get_db)):
    """
    删除医疗记录
    
    Args:
        record_id: 记录 ID
        db: 数据库会话
        
    Returns:
        删除结果
    """
    record = db.query(MedicalRecordDB).filter(MedicalRecordDB.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    # 删除图片文件
    try:
        image_path = UPLOAD_DIR / record.image_path
        if image_path.exists():
            os.remove(image_path)
    except Exception as e:
        logger.warning(f"删除图片文件失败: {e}")
    
    # 删除数据库记录
    db.delete(record)
    db.commit()
    
    logger.info(f"记录已删除，ID: {record_id}")
    return {"success": True, "message": "删除成功"}


@app.get("/api/statistics", response_model=StatisticsResponse)
async def get_statistics(db: Session = Depends(get_db)):
    """
    获取统计信息
    
    Args:
        db: 数据库会话
        
    Returns:
        统计数据
    """
    # 总记录数
    total_records = db.query(func.count(MedicalRecordDB.id)).scalar()
    
    # 日期范围
    date_range = {
        "earliest": None,
        "latest": None
    }
    earliest = db.query(func.min(MedicalRecordDB.date)).scalar()
    latest = db.query(func.max(MedicalRecordDB.date)).scalar()
    if earliest:
        date_range["earliest"] = earliest
    if latest:
        date_range["latest"] = latest
    
    # 病证分布（简化版，实际应该做更复杂的分组）
    diagnosis_records = db.query(MedicalRecordDB.diagnosis).filter(
        MedicalRecordDB.diagnosis.isnot(None)
    ).limit(100).all()
    diagnosis_distribution = []
    diagnosis_count = {}
    for record in diagnosis_records:
        diag = record.diagnosis
        if diag:
            diagnosis_count[diag] = diagnosis_count.get(diag, 0) + 1
    
    for diag, count in sorted(diagnosis_count.items(), key=lambda x: x[1], reverse=True)[:10]:
        diagnosis_distribution.append({"name": diag, "count": count})
    
    # 最近记录
    recent_records = db.query(MedicalRecordDB).order_by(
        MedicalRecordDB.created_at.desc()
    ).limit(5).all()
    
    return StatisticsResponse(
        total_records=total_records,
        date_range=date_range,
        diagnosis_distribution=diagnosis_distribution,
        medication_frequency=[],  # 可以类似病证分布实现
        recent_records=[MedicalRecord.model_validate(r) for r in recent_records]
    )


@app.get("/api/images/{filename}")
async def get_image(filename: str):
    """
    获取上传的图片
    
    Args:
        filename: 文件名
        
    Returns:
        图片文件
    """
    file_path = UPLOAD_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="图片不存在")
    return FileResponse(file_path)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
