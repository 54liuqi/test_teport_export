# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本实现假的信号源，用于多仪器联调测试。
"""

class FakeSignalGenerator:
    def __init__(self):
        self.frequency_hz = 1e9
        self.power_dbm = -10
        self.output_state = False

    def write(self, cmd: str):
        cmd_upper = cmd.strip().upper()
        parts = cmd_upper.split()

        if cmd_upper.startswith("FREQ ") and len(parts) >= 2:
            self.frequency_hz = float(parts[-1])
        elif cmd_upper.startswith("POW ") and len(parts) >= 2:
            self.power_dbm = float(parts[-1])
        elif cmd_upper.startswith("OUTP ON"):
            self.output_state = True
        elif cmd_upper.startswith("OUTP OFF"):
            self.output_state = False

    def query(self, cmd: str):
        cmd_upper = cmd.strip().upper()

        if cmd_upper == "*IDN?":
            return "Rohde&Schwarz,SMBV100A,9876.0001.01,3.20"
        if cmd_upper == "FREQ?":
            return str(self.frequency_hz)
        if cmd_upper == "POW?":
            return str(self.power_dbm)
        if cmd_upper == "OUTP?":
            return "1" if self.output_state else "0"
        if cmd_upper == "*OPC?":
            return "1"

        return ""

    def close(self):
        pass