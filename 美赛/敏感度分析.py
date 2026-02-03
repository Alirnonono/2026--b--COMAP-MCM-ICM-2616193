import numpy as np
import matplotlib.pyplot as plt
TARGET_MASS = 100_000_000
ELEVATOR_CAPEX = 30_000_000_000
ELEVATOR_OPEX_UNIT = 220_462.26
ELEVATOR_RATE_YEAR = 179_000 * 3
PHYSICAL_LIMIT = 5000
X0_LOG = 40
ROCKET_PAYLOAD = 125

# 默认基准值 (Base Case)
BASE_K = 0.15
BASE_ROCKET_COST = 100_000_000
BASE_FAIL_RATE = 0.015

def run_quick_simulation(k_val, rocket_cost, fail_rate):
    """
    快速估算总成本 (混合方案 C, 假设火箭用50年)
    """
    rocket_years = 50
    mass = 0
    total_cost = ELEVATOR_CAPEX
    
    # 阶段1: 混合
    for t in range(rocket_years):
        # 逻辑斯蒂产能
        n_theoretical = PHYSICAL_LIMIT / (1 + np.exp(-k_val * (t - X0_LOG)))
        
        # 考虑故障率带来的运力损失 (简化期望值)
        # 实际成功发射 = 理论 * (1 - 故障率)
        n_actual = n_theoretical * (1 - fail_rate)
        
        mass += (n_actual * ROCKET_PAYLOAD) + ELEVATOR_RATE_YEAR
        
        # 成本: 即使失败也要付发射费 + 额外维修惩罚(假设是发射费的2倍)
        penalty_cost = n_theoretical * fail_rate * rocket_cost * 2
        launch_cost = n_theoretical * rocket_cost
        
        total_cost += launch_cost + penalty_cost + 13_000_000 # 固定年费
        
        if mass >= TARGET_MASS: break
        
    # 阶段2: 纯电梯
    rem = max(0, TARGET_MASS - mass)
    total_cost += rem * ELEVATOR_OPEX_UNIT
    
    return total_cost / 1e12 # 返回万亿

# 计算基准结果
base_result = run_quick_simulation(BASE_K, BASE_ROCKET_COST, BASE_FAIL_RATE)

# ==========================================
# 2. 扰动分析 (Perturbation Analysis)
# ==========================================
# 我们让每个参数在 -50% 到 +50% 之间变化
percentages = np.linspace(-0.5, 0.5, 20)
x_axis = percentages * 100 # 转换为百分比
res_k = []
for p in percentages:
    new_k = BASE_K * (1 + p)
    res_k.append(run_quick_simulation(new_k, BASE_ROCKET_COST, BASE_FAIL_RATE))

# B. 分析 火箭成本 (Unit Cost)
res_cost = []
for p in percentages:
    new_c = BASE_ROCKET_COST * (1 + p)
    res_cost.append(run_quick_simulation(BASE_K, new_c, BASE_FAIL_RATE))

# C. 分析 故障率 (Failure Rate)
res_fail = []
for p in percentages:
    new_f = BASE_FAIL_RATE * (1 + p) # 注意：这里是在 1.5% 的基础上增减
    res_fail.append(run_quick_simulation(BASE_K, BASE_ROCKET_COST, new_f))

# ==========================================
# 3. 绘图 (Spider Plot 风格)
# ==========================================
plt.figure(figsize=(10, 6))

# 画三条线
plt.plot(x_axis, res_k, label='Tech Growth Rate (k)', linewidth=3, color='#87ccf6', marker='o')
plt.plot(x_axis, res_cost, label='Rocket Unit Cost', linewidth=3, color='#ffd180', marker='s')
plt.plot(x_axis, res_fail, label='Failure Rate', linewidth=3, color='#87c289', marker='^')

# 基准线
plt.axhline(base_result, color='gray', linestyle='--', label='Baseline Cost')
plt.axvline(0, color='gray', linestyle='--', alpha=0.3)

plt.title('Sensitivity Analysis: Impact of Parameter Variation on Total Cost', fontsize=14)
plt.xlabel('Parameter Change (%)', fontsize=12)
plt.ylabel('Total Project Cost (Trillion USD)', fontsize=12)
plt.grid(True, linestyle='--', alpha=0.3)
plt.legend()

# 添加文字说明

plt.tight_layout()
plt.show()