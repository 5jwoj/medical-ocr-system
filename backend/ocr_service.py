from paddleocr import PaddleOCR
from PIL import Image
import re
from typing import Dict, Optional
from dateutil import parser as date_parser
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OCRService:
    """OCR 识别服务"""
    
    def __init__(self):
        """初始化 PaddleOCR"""
        try:
            self.ocr = PaddleOCR(
                use_angle_cls=True,  # 使用角度分类器
                lang="ch",  # 中文识别
                use_gpu=False,  # 使用 CPU
                show_log=False  # 不显示日志
            )
            logger.info("PaddleOCR 初始化成功")
        except Exception as e:
            logger.error(f"PaddleOCR 初始化失败: {e}")
            raise

    def extract_text(self, image_path: str) -> str:
        """
        从图片中提取文字
        
        Args:
            image_path: 图片路径
            
        Returns:
            提取的文字内容
        """
        try:
            # 检查文件是否存在
            import os
            if not os.path.exists(image_path):
                logger.error(f"图片文件不存在: {image_path}")
                return ""
            
            # 尝试用 PIL 打开图片验证格式
            try:
                img = Image.open(image_path)
                img.verify()  # 验证图片完整性
                logger.info(f"图片文件有效: {image_path}, 格式: {img.format}, 大小: {img.size}")
            except Exception as e:
                logger.error(f"图片文件无效或损坏: {image_path}, 错误: {e}")
                return ""
            
            # OCR 识别
            result = self.ocr.ocr(image_path, cls=True)
            
            if not result or not result[0]:
                logger.warning(f"OCR 未识别到任何文字: {image_path}")
                return ""
            
            # 合并所有识别的文字
            text_lines = [line[1][0] for line in result[0]]
            full_text = "\n".join(text_lines)
            
            logger.info(f"成功提取文字，共 {len(text_lines)} 行")
            return full_text
            
        except Exception as e:
            logger.error(f"文字提取失败: {e}", exc_info=True)
            return ""

    def extract_date(self, text: str) -> Optional[str]:
        """
        提取日期信息
        
        支持格式：
        - 2024年12月1日
        - 2024-12-01
        - 2024/12/01
        - 12月1日
        """
        # 常见日期模式
        date_patterns = [
            r'(\d{4})年(\d{1,2})月(\d{1,2})日',
            r'(\d{4})-(\d{1,2})-(\d{1,2})',
            r'(\d{4})/(\d{1,2})/(\d{1,2})',
            r'(\d{1,2})月(\d{1,2})日',
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                try:
                    # 尝试解析日期
                    date_str = match.group(0)
                    # 标准化格式
                    if '年' in date_str:
                        parts = re.findall(r'\d+', date_str)
                        if len(parts) == 3:
                            return f"{parts[0]}-{parts[1].zfill(2)}-{parts[2].zfill(2)}"
                        elif len(parts) == 2:
                            # 只有月日，使用当前年份
                            from datetime import datetime
                            year = datetime.now().year
                            return f"{year}-{parts[0].zfill(2)}-{parts[1].zfill(2)}"
                    else:
                        return date_str
                except Exception:
                    continue
        
        return None

    def extract_diagnosis(self, text: str) -> Optional[str]:
        """
        提取病证信息
        
        查找关键词：诊断、病证、疾病、症状等
        """
        keywords = ['诊断', '病证', '疾病', '症状', '中医诊断', '西医诊断']
        
        for keyword in keywords:
            # 查找关键词后的内容
            pattern = f'{keyword}[：:]\s*(.+?)(?:\n|$)'
            match = re.search(pattern, text)
            if match:
                diagnosis = match.group(1).strip()
                # 限制长度
                if len(diagnosis) > 200:
                    diagnosis = diagnosis[:200] + "..."
                return diagnosis
        
        # 如果没有找到明确标注，尝试查找常见病名
        common_diseases = re.findall(r'(感冒|发烧|咳嗽|头痛|胃痛|腹泻|失眠|高血压|糖尿病|冠心病|支气管炎|肺炎|胃炎|肝炎)', text)
        if common_diseases:
            return '、'.join(set(common_diseases))
        
        return None

    def extract_medication(self, text: str) -> Optional[str]:
        """
        提取用药信息
        
        查找关键词：用药、处方、药物等
        """
        keywords = ['用药', '处方', '药物', '中药', '西药', '服用']
        
        for keyword in keywords:
            # 查找关键词后的内容
            pattern = f'{keyword}[：:]\s*(.+?)(?:\n\n|$)'
            match = re.search(pattern, text, re.DOTALL)
            if match:
                medication = match.group(1).strip()
                # 限制长度
                if len(medication) > 500:
                    medication = medication[:500] + "..."
                return medication
        
        # 查找常见药物名称模式
        med_pattern = r'(\w+片|\w+胶囊|\w+颗粒|\w+丸|\w+散|\w+汤)'
        medications = re.findall(med_pattern, text)
        if medications:
            return '、'.join(medications[:10])  # 最多前10个
        
        return None

    def analyze_image(self, image_path: str) -> Dict[str, Optional[str]]:
        """
        分析医疗记录图片，提取所有信息
        
        Args:
            image_path: 图片路径
            
        Returns:
            包含日期、病证、用药和原始文本的字典
        """
        # 提取文字
        raw_text = self.extract_text(image_path)
        
        if not raw_text:
            logger.warning("未能提取到任何文字")
            return {
                "date": None,
                "diagnosis": None,
                "medication": None,
                "raw_text": ""
            }
        
        # 提取各项信息
        date = self.extract_date(raw_text)
        diagnosis = self.extract_diagnosis(raw_text)
        medication = self.extract_medication(raw_text)
        
        logger.info(f"信息提取完成 - 日期: {date}, 病证: {diagnosis is not None}, 用药: {medication is not None}")
        
        return {
            "date": date,
            "diagnosis": diagnosis,
            "medication": medication,
            "raw_text": raw_text
        }
