# -*- coding: utf-8 -*-
test_code1 = """print('Hello World')"""

test_code2 = """import numpy as np
import matplotlib.pyplot as plt

# 创建数据
x = np.linspace(0, 4 * np.pi, 200)  # 生成0到4π之间的200个点
y_sin = np.sin(x)                   # 正弦值
y_cos = np.cos(x)                   # 余弦值

# 创建图形和坐标轴
plt.figure(figsize=(10, 6))         # 设置图像大小
plt.plot(x, y_sin, 'b-', linewidth=2, label='sin(x)')   # 绘制正弦波（蓝色实线）
plt.plot(x, y_cos, 'r--', linewidth=2, label='cos(x)')  # 绘制余弦波（红色虚线）

# 添加标题和标签
plt.title('Sine and Cosine Waves', fontsize=14)
plt.xlabel('x', fontsize=12)
plt.ylabel('y', fontsize=12)
plt.legend()  # 显示图例

# 添加网格
plt.grid(alpha=0.3)
"""
