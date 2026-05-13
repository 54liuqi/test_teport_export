# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本定义测试报告数据模型。
"""

from dataclasses import dataclass, field
from typing import List, Dict


@dataclass
class ResultItem:
    title: str
    status: str = "PASS"
    image_paths: List[str] = field(default_factory=list)
    config_info: Dict[str, str] = field(default_factory=dict)
    system_info: Dict[str, str] = field(default_factory=dict)
    extra_info: Dict[str, str] = field(default_factory=dict)
    summary: str = ""


@dataclass
class TestReportData:
    test_name: str
    timestamp: str
    company_name: str = "N/A"
    overall_status: str = "PASS"
    result_items: List[ResultItem] = field(default_factory=list)