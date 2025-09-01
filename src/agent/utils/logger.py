# -*- coding: utf-8 -*-
import sys
import logging


def setup_logger():
    # 创建记录器
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.DEBUG)  # 设置最低日志级别

    # 确保只添加一次处理器（避免重复日志）
    if not logger.handlers:
        # 创建控制台处理器
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.DEBUG)  # 控制台输出所有级别日志

        # 创建自定义格式化器（带颜色）
        class ColorFormatter(logging.Formatter):
            # ANSI 颜色代码
            GREEN = '\033[92m'
            RESET = '\033[0m'

            def format(self, record):
                # 调用父类格式化
                message = super().format(record)

                # 为 INFO 级别添加绿色
                if record.levelno == logging.INFO:
                    return f"{self.GREEN}{message}{self.RESET}"
                return message

        # 创建格式化器
        formatter = ColorFormatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(formatter)

        # 添加处理器到记录器
        logger.addHandler(console_handler)
    return logger


logger = setup_logger()
