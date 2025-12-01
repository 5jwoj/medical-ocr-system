from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class MedicalRecordBase(BaseModel):
    """医疗记录基础模型"""
    date: Optional[str] = Field(None, description="就诊日期")
    diagnosis: Optional[str] = Field(None, description="病证诊断")
    medication: Optional[str] = Field(None, description="用药信息")
    raw_text: Optional[str] = Field(None, description="OCR 原始文本")
    notes: Optional[str] = Field(None, description="备注")


class MedicalRecordCreate(MedicalRecordBase):
    """创建医疗记录请求模型"""
    image_path: str = Field(..., description="图片存储路径")


class MedicalRecordUpdate(BaseModel):
    """更新医疗记录请求模型"""
    date: Optional[str] = None
    diagnosis: Optional[str] = None
    medication: Optional[str] = None
    notes: Optional[str] = None


class MedicalRecord(MedicalRecordBase):
    """医疗记录响应模型"""
    id: int
    image_path: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UploadResponse(BaseModel):
    """上传响应模型"""
    success: bool
    message: str
    record: Optional[MedicalRecord] = None


class StatisticsResponse(BaseModel):
    """统计响应模型"""
    total_records: int
    date_range: dict
    diagnosis_distribution: List[dict]
    medication_frequency: List[dict]
    recent_records: List[MedicalRecord]
