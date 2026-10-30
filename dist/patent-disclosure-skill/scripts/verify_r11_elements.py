#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中国版权保护中心（CPCC）最新版 R11 计算机软件著作权登记要素字数与规范校验器
用于在提交网申或交接前，自动验证各项申报字段是否符合官方字数与格式红线要求。
"""

import sys
import os
import json
from pathlib import Path
from dataclasses import dataclass
from typing import List, Tuple, Dict, Any

if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

@dataclass
class ValidationRule:
    field_name: str
    min_len: int
    max_len: int
    required: bool = True
    description: str = ""

RULES = [
    ValidationRule("开发的硬件环境", 1, 50, True, "截图字段：开发硬件，上限50字"),
    ValidationRule("运行的硬件环境", 1, 50, True, "截图字段：运行硬件，上限50字"),
    ValidationRule("开发该软件的操作系统", 1, 50, True, "截图字段：开发操作系统，上限50字"),
    ValidationRule("软件开发环境 / 开发工具", 1, 50, True, "截图字段：开发工具，上限50字"),
    ValidationRule("该软件的运行平台 / 操作系统", 1, 50, True, "截图字段：运行平台，上限50字"),
    ValidationRule("软件运行支撑环境 / 支持软件", 1, 50, True, "截图字段：运行支撑环境，上限50字"),
    ValidationRule("编程语言补充说明", 0, 120, False, "截图字段：若有需要输入其他编程语言，上限120字"),
    ValidationRule("开发目的", 1, 50, True, "截图字段：开发目的，上限50字"),
    ValidationRule("面向领域 / 行业", 1, 50, True, "截图字段：面向领域/行业，上限50字"),
    ValidationRule("软件的主要功能", 500, 1300, True, "截图字段：主要功能，官网强制要求 500~1300 字！低于500字系统报错阻止提交"),
    ValidationRule("软件的技术特点说明", 1, 100, True, "截图字段：技术特点输入框，上限100字"),
]

def validate_field(field_name: str, text: str, min_len: int, max_len: int) -> Tuple[bool, str]:
    length = len(text)
    if length < min_len:
        return False, f"字数不足！当前为 {length} 字，要求不少于 {min_len} 字"
    if length > max_len:
        return False, f"超长截断！当前为 {length} 字，超出上限 {max_len} 字（超长 {length - max_len} 字）"
    return True, f"合规（当前：{length} 字，范围：{min_len}~{max_len} 字）"

def audit_elements(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    all_passed = True
    report = []
    
    report.append("=" * 70)
    report.append("【中国版权保护中心（CPCC）R11 软著申报要素规范核验报告】")
    report.append("=" * 70)
    
    # 检查源程序量
    code_lines = data.get("源程序量")
    if code_lines is not None:
        try:
            lines_val = int(code_lines)
            if lines_val > 0:
                report.append(f"✅ [通过] 源程序量: {lines_val:,} 行 (整数格式正确)")
            else:
                report.append(f"❌ [失败] 源程序量必须大于0，当前为: {lines_val}")
                all_passed = False
        except ValueError:
            report.append(f"❌ [失败] 源程序量必须为纯整数，当前为: {code_lines}")
            all_passed = False

    # 检查各文本字段
    for rule in RULES:
        val = data.get(rule.field_name, "").strip()
        passed, msg = validate_field(rule.field_name, val, rule.min_len, rule.max_len)
        icon = "✅ [通过]" if passed else "❌ [失败]"
        report.append(f"{icon} {rule.field_name} (限 {rule.min_len}~{rule.max_len} 字): {msg}")
        if not passed:
            all_passed = False
            
    report.append("-" * 70)
    if all_passed:
        report.append("🎉 恭喜！全部填报字段均严格符合官网 R11 申报系统的字数与格式红线要求！可放心录入。")
    else:
        report.append("⚠️ 警告：检测到不符合官网字数红线的字段，请根据上述提示修正后再录入系统。")
    report.append("=" * 70)
    
    return all_passed, report

if __name__ == "__main__":
    sample_data = {
        "开发的硬件环境": "Intel Core i7/i9处理器，16GB内存，512GB SSD存储，具备网络及USB接口",
        "运行的硬件环境": "x86_64架构CPU，8GB内存，NVIDIA GPU或通用显卡，10GB可用空间",
        "开发该软件的操作系统": "Windows 10 / Windows 11 64位专业版操作系统",
        "软件开发环境 / 开发工具": "VS Code、PyCharm、Node.js 20、Git",
        "该软件的运行平台 / 操作系统": "Windows 10 / Windows 11 64位操作系统",
        "软件运行支撑环境 / 支持软件": "Python 3.11、PyTorch 2.6、Flask 3.1、Electron 30",
        "编程语言补充说明": "Python, JavaScript, HTML, CSS",
        "源程序量": 12769,
        "开发目的": "解决承压管道焊缝检测中人工耗时长、缺陷易漏检与追溯困难问题，实现自动化辅助检测与质量追溯。",
        "面向领域 / 行业": "石油化工、能源动力及特种承压设备制造中管道焊缝无损检测与智能质检领域。",
        "软件的主要功能": "本软件面向高热高压流体管道制造与运维场景，提供针对管道焊缝质量的自动化辅助检测、形态计量与数字化追溯功能。软件具备以下核心功能模块：\n1. 焊缝图像缺陷智能检测与定位：支持常见格式（JPG/PNG/BMP等）焊缝图像的导入与解析，调用预置轻量化目标检测模型进行实时推理，自动识别烧穿、污染、未熔合、飞溅、表面裂纹、咬边等典型焊缝表面缺陷，在图像上精确标定缺陷边界框坐标并给出置信度分数；\n2. 交互式可视化与参数审查：提供Web与桌面可视化操作界面，支持用户自定义调整检测置信度阈值并实时刷新检测结果；界面采用多色标注框直观呈现缺陷位置，同步在侧边栏以结构化列表展示缺陷详细属性，支持缺陷条目高亮联动与数量统计面板动态展示；\n3. 几何形态参数辅助计量：根据检测输出的缺陷边界框自动估算缺陷像素宽度、像素高度、长宽比及分布位置，为缺陷等级划分提供客观几何形态度量参考；\n4. 工业规范辅助评定：内置工程评定规则库，依据检测到的缺陷类型、几何尺寸与密集程度进行逻辑匹配，给出合规性预警与辅助处理建议；\n5. 视频流式抽帧与时空关联去重：支持导入本地焊缝连续检测视频，按设定步长进行流式抽帧检测，采用类别约束与跨帧交并比（IoU）匹配算法对相邻帧中的重复缺陷进行关联去重，输出关键缺陷帧及标注后的检测视频；\n6. 结构化质检报告生成与导出：单次检测任务完成后，系统自动汇总工程标识、检测时间、缺陷统计明细及评定结论，生成标准化JSON数据及Markdown文档，支持一键下载单任务ZIP报告包，并提供标准A4排版页面供浏览器或系统直接打印及另存为PDF归档文件；\n7. 桌面与网页双入口及资产留存：基于Web架构并集成Electron桌面运行环境，提供便捷的离线启动与交互体验；支持工程标识录入与最近上传媒体快速复用，便于质检人员进行复核审查与工程资料全流程数字化追溯。",
        "软件的技术特点说明": "系统基于Python后端与Electron桌面架构，集成YOLO11n检测算法与OpenCV流处理，结合跨帧IoU去重与规则引擎，支持CPU/GPU推理、结构化数据保存及A4质检报告导出。"
    }
    
    passed, report_lines = audit_elements(sample_data)
    print("\n".join(report_lines))
    sys.exit(0 if passed else 1)
