# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本实现 SMW200A 矢量信号源驱动封装。

主要功能：
    - 仪器复位
    - 设置载波频率和功率
    - 配置16QAM数字调制
    - 设置符号速率
    - 设置RRC滤波和滚降系数
    - 控制RF输出开关

说明：
    由于不同固件版本、选件、调制应用包可能存在 SCPI 差异，
    实际使用时请根据你的 SMW200A 编程手册核对指令。
"""

class SMW200ADriver:
    def __init__(self, instrument):
        self.inst = instrument

    def reset(self):
        self.inst.write("*RST")
        self.inst.write("*CLS")

    def set_rf_frequency(self, freq_hz):
        self.inst.write(f"SOUR:FREQ {freq_hz}")

    def set_rf_power(self, power_dbm):
        self.inst.write(f"SOUR:POW {power_dbm}")

    def configure_16qam_baseband(self, symbol_rate_hz, rolloff=0.2):
        """
        说明：
            以下 SCPI 为示例风格，SMW 实际数字调制指令可能因选件/应用不同而略有差异。
            如实际运行时有报错，请根据 SMW200A 手册修正为你的设备对应命令。
        """
        self.inst.write("SOUR:BB:ARB:STAT OFF")
        self.inst.write("SOUR:DM:STAT ON")
        self.inst.write("SOUR:DM:FORM QAM16")
        self.inst.write(f"SOUR:DM:SRAT {symbol_rate_hz}")
        self.inst.write("SOUR:DM:FILT:TYPE RRC")
        self.inst.write(f"SOUR:DM:FILT:PAR {rolloff}")

    def rf_on(self):
        self.inst.write("OUTP ON")

    def rf_off(self):
        self.inst.write("OUTP OFF")

    def get_state(self):
        info = {}
        try:
            info["IDN"] = self.inst.query("*IDN?").strip()
        except Exception:
            info["IDN"] = "N/A"

        try:
            info["RF Frequency (Hz)"] = self.inst.query("SOUR:FREQ?").strip()
        except Exception:
            info["RF Frequency (Hz)"] = "N/A"

        try:
            info["RF Power (dBm)"] = self.inst.query("SOUR:POW?").strip()
        except Exception:
            info["RF Power (dBm)"] = "N/A"

        try:
            outp = self.inst.query("OUTP?").strip()
            info["RF Output"] = "ON" if outp in ["1", "ON"] else "OFF"
        except Exception:
            info["RF Output"] = "N/A"

        return info