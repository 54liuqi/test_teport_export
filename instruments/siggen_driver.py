# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本实现信号源驱动封装。
"""

class SignalGeneratorDriver:
    def __init__(self, instrument):
        self.inst = instrument

    def reset(self):
        self.inst.write("*RST")
        self.inst.write("*CLS")

    def set_frequency(self, freq_hz):
        self.inst.write(f"FREQ {freq_hz}")

    def set_power(self, power_dbm):
        self.inst.write(f"POW {power_dbm}")

    def output_on(self):
        self.inst.write("OUTP ON")

    def output_off(self):
        self.inst.write("OUTP OFF")

    def get_state(self):
        info = {}
        try:
            info["IDN"] = self.inst.query("*IDN?").strip()
        except Exception:
            info["IDN"] = "N/A"

        try:
            info["Frequency (Hz)"] = self.inst.query("FREQ?").strip()
        except Exception:
            info["Frequency (Hz)"] = "N/A"

        try:
            info["Power (dBm)"] = self.inst.query("POW?").strip()
        except Exception:
            info["Power (dBm)"] = "N/A"

        try:
            outp = self.inst.query("OUTP?").strip()
            info["Output State"] = "ON" if outp == "1" else "OFF"
        except Exception:
            info["Output State"] = "N/A"

        return info