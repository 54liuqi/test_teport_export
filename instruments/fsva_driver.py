# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本实现 FSVA 仪器驱动封装。

主要功能：
    - 仪器复位
    - 基础频谱参数配置
    - 单次扫描
    - 获取轨迹数据
    - 获取系统信息
    - 获取当前配置
    - 峰值 Marker 查找
    - 保存仪器屏幕截图

说明：
    当前截图实现采用：
        1. MMEM:NAME 指定仪器内部截图文件名
        2. HCOP:IMM1 触发截图保存
        3. MMEM:DATA? 读取仪器内部截图文件
    当前临时截图目录固定为：
        C:\R_S\
"""

import os
import time


class FSVADriver:
    def __init__(self, instrument):
        self.inst = instrument

    def reset(self):
        self.inst.write("*RST")
        self.inst.write("*CLS")
        time.sleep(0.2)

    def basic_setup(self, center_freq_hz, span_hz, rbw_hz, vbw_hz, ref_level_dbm=0):
        self.inst.write("INST SAN")
        self.inst.write(f"FREQ:CENT {center_freq_hz}")
        self.inst.write(f"FREQ:SPAN {span_hz}")
        self.inst.write(f"BAND {rbw_hz}")
        self.inst.write(f"BAND:VID {vbw_hz}")
        self.inst.write(f"DISP:TRAC:Y:RLEV {ref_level_dbm}")
        self.inst.write("INIT:CONT OFF")

    def single_sweep(self):
        self.inst.write("INIT:IMM")
        self.inst.query("*OPC?")

    def get_trace_data(self):
        trace_str = self.inst.query("TRAC:DATA? TRACE1")
        y_data = [float(x) for x in trace_str.split(",") if x.strip()]

        start_freq = float(self.inst.query("FREQ:STAR?"))
        stop_freq = float(self.inst.query("FREQ:STOP?"))

        if len(y_data) > 1:
            step = (stop_freq - start_freq) / (len(y_data) - 1)
            x_data = [start_freq + i * step for i in range(len(y_data))]
        else:
            x_data = [start_freq]

        return x_data, y_data

    def get_system_info(self):
        info = {}
        try:
            info["IDN"] = self.inst.query("*IDN?").strip()
        except Exception:
            info["IDN"] = "N/A"

        try:
            info["Firmware Version"] = self.inst.query("SYST:VERS?").strip()
        except Exception:
            info["Firmware Version"] = "N/A"

        try:
            info["Options"] = self.inst.query("*OPT?").strip()
        except Exception:
            info["Options"] = "N/A"

        return info

    def get_current_config(self):
        cfg = {}
        try:
            cfg["Center Frequency (Hz)"] = self.inst.query("FREQ:CENT?").strip()
            cfg["Span (Hz)"] = self.inst.query("FREQ:SPAN?").strip()
            cfg["RBW (Hz)"] = self.inst.query("BAND?").strip()
            cfg["VBW (Hz)"] = self.inst.query("BAND:VID?").strip()
            cfg["Ref Level (dBm)"] = self.inst.query("DISP:TRAC:Y:RLEV?").strip()
        except Exception:
            pass
        return cfg

    def find_peak_marker(self, x_data, y_data):
        if not x_data or not y_data or len(x_data) != len(y_data):
            return {
                "Marker Frequency (Hz)": "N/A",
                "Marker Level (dBm)": "N/A"
            }

        max_idx = y_data.index(max(y_data))
        return {
            "Marker Frequency (Hz)": f"{x_data[max_idx]}",
            "Marker Level (dBm)": f"{y_data[max_idx]}"
        }

    def save_screenshot(self, image_path):
        """
        说明：
            使用 FSVA 本地文件保存 + 远程读取方式抓屏。

        流程：
            1. 在仪器内部 C:\\R_S\\ 目录下定义一个临时 PNG 文件路径
            2. 执行硬拷贝保存到该文件
            3. 使用 MMEM:DATA? 读回文件二进制数据
            4. 保存到本地 image_path
        """
        remote_file = r"C:\R_S\temp_fsva_screen.png"

        # 1. 设置截图文件名
        self.inst.write(f"MMEM:NAME '{remote_file}'")

        # 2. 触发硬拷贝
        self.inst.write("HCOP:IMM1")
        self.inst.query("*OPC?")

        # 3. 从仪器读取文件二进制内容
        data = self.inst.query_binary_values(
            f"MMEM:DATA? '{remote_file}'",
            datatype='B',
            container=bytes
        )

        # 4. 保存到本地
        os.makedirs(os.path.dirname(image_path), exist_ok=True)
        with open(image_path, "wb") as f:
            f.write(data)

        return image_path