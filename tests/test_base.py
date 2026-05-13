# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本定义自动测试基类。
"""

from abc import ABC, abstractmethod


class TestBase(ABC):
    @abstractmethod
    def run(self):
        pass