# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本实现假的 FSVA 仪器，用于无真实硬件时调试。
"""

import math
import random


class FakeFSVAInstrument:
    def __init__(self):
        self.timeout = 5000
        self.center_freq = 1e9
        self.span = 400e6
        self.rbw = 1e6
        self.vbw = 1e6
        self.ref_level = 0
        self.trace_points = 1001
        self.options = "B4,K7,K40"

    def write(self, cmd: str):
        cmd_upper = cmd.strip().upper()
        if cmd_upper.startswith("FREQ:CENT"):
            self.center_freq = float(cmd_upper.split()[-1])
        elif cmd_upper.startswith("FREQ:SPAN"):
            self.span = float(cmd_upper.split()[-1])
        elif cmd_upper.startswith("BAND:VID"):
            self.vbw = float(cmd_upper.split()[-1])
        elif cmd_upper.startswith("BAND "):
            self.rbw = float(cmd_upper.split()[-1])
        elif cmd_upper.startswith("DISP:TRAC:Y:RLEV"):
            self.ref_level = float(cmd_upper.split()[-1])

    def query(self, cmd: str):
        cmd_upper = cmd.strip().upper()

        if cmd_upper == "*IDN?":
            return "Rohde&Schwarz,FSVA,1337.0001.02,4.90"
        if cmd_upper == "SYST:VERS?":
            return "4.90"
        if cmd_upper == "*OPT?":
            return self.options
        if cmd_upper == "*OPC?":
            return "1"
        if cmd_upper == "FREQ:CENT?":
            return str(self.center_freq)
        if cmd_upper == "FREQ:SPAN?":
            return str(self.span)
        if cmd_upper == "BAND?":
            return str(self.rbw)
        if cmd_upper == "BAND:VID?":
            return str(self.vbw)
        if cmd_upper == "DISP:TRAC:Y:RLEV?":
            return str(self.ref_level)
        if cmd_upper == "FREQ:STAR?":
            return str(self.center_freq - self.span / 2)
        if cmd_upper == "FREQ:STOP?":
            return str(self.center_freq + self.span / 2)
        if cmd_upper == "TRAC:DATA? TRACE1":
            return self._generate_trace_data()

        return ""

    def close(self):
        pass

    def _generate_trace_data(self):
        start_freq = self.center_freq - self.span / 2
        stop_freq = self.center_freq + self.span / 2
        peak_freq = self.center_freq + self.span * 0.08
        noise_floor = -85
        data = []

        for i in range(self.trace_points):
            freq = start_freq + (stop_freq - start_freq) * i / (self.trace_points - 1)
            signal = 30 * math.exp(-((freq - peak_freq) ** 2) / (2 * (self.span / 18) ** 2))
            ripple = 2.5 * math.sin(i / 40.0)
            noise = random.uniform(-2, 2)
            amp = noise_floor + signal + ripple + noise
            data.append(f"{amp:.3f}")

        return ",".join(data)