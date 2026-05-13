# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本实现仪器工厂模块。

主要功能：
    - 根据测试名称和仪器角色，从系统配置中找到对应仪器
    - 支持真仪器和假仪器模式
    - 统一返回仪器对象
"""

from core.utils import safe_get
from core.logger import setup_logger
from instruments.visa_manager import VisaInstrumentManager
from instruments.fake_fsva import FakeFSVAInstrument
from instruments.fake_siggen import FakeSignalGenerator

logger = setup_logger()


class InstrumentFactory:
    @staticmethod
    def create_instrument_by_test(system_config, test_name, instrument_role):
        use_fake = safe_get(system_config, ["system", "use_fake_instrument"], True)

        instrument_alias = safe_get(system_config, ["test_instruments", test_name, instrument_role], None)
        if not instrument_alias:
            logger.error(f"测试 {test_name} 未配置仪器角色 {instrument_role}")
            return None

        instrument_info = safe_get(system_config, ["instruments", instrument_alias], None)
        if not instrument_info:
            logger.error(f"未找到仪器注册信息: {instrument_alias}")
            return None

        instrument_type = instrument_info.get("type", "").lower()

        if use_fake:
            if instrument_type == "fsva":
                logger.info(f"使用假仪器模式：{instrument_alias} -> Fake FSVA")
                return FakeFSVAInstrument()
            if instrument_type == "signal_generator":
                logger.info(f"使用假仪器模式：{instrument_alias} -> Fake Signal Generator")
                return FakeSignalGenerator()
            if instrument_type == "smw200a":
                logger.error("当前未实现 Fake SMW200A，请使用真实仪器模式")
                return None

            logger.error(f"假仪器模式暂未实现该类型仪器: {instrument_type}")
            return None

        visa_resource = instrument_info.get("visa_resource", "")
        timeout = instrument_info.get("timeout_ms", 5000)

        visa_manager = VisaInstrumentManager()
        visa_manager.open_resource_manager()
        visa_manager.list_resources()
        inst = visa_manager.connect_instrument(visa_resource, timeout)

        if inst is not None:
            logger.info(f"测试 {test_name} 的仪器 {instrument_role} 已连接: {instrument_alias}")

        return inst