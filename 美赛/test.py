import numpy as np
import matplotlib.pyplot as plt

# ==========================================
# 1. 核心计算逻辑 (保持不变)
# ==========================================
TARGET_MASS = 100_000_000
ELEVATOR_CAPEX = 30_000_000_000
ELEVATOR_OPEX_UNIT = 220_462.26
ELEVATOR_RATE_YEAR = 179_000 * 3
ROCKET_FIXED_YEARLY = 13_000_000
ROCKET_COST_PER_LAUNCH = 100_000_000
ROCKET_PAYLOAD = 125
PHYSICAL_LIMIT = 3650
K_LOG = 0.15
X0_LOG = 40

def logistic_launches_at_year(t):
    return PHYSICAL_LIMIT / (1 + np.exp(-K_LOG * (t - X0_LOG)))

def calculate_outcome(rocket_active_years):
    mass_transported = 0
    rocket_launches_count = 0
    rocket_fixed_cost = 0
    
    # 阶段 1: 混合运输
    for t in range(int(rocket_active_years)):
        n_launch = logistic_launches_at_year(t)
        rocket_launches_count += n_launch
        mass_transported += (n_launch * ROCKET_PAYLOAD) + ELEVATOR_RATE_YEAR
        rocket_fixed_cost += ROCKET_FIXED_YEARLY
        
        if mass_transported >= TARGET_MASS:
            actual_duration = t + 1
            total_c = ELEVATOR_CAPEX + (TARGET_MASS * ELEVATOR_OPEX_UNIT) + \
                      (rocket_launches_count * ROCKET_COST_PER_LAUNCH) + rocket_fixed_cost
            return actual_duration, total_c

    # 阶段 2: 纯电梯收尾
    mass_remaining = max(0, TARGET_MASS - mass_transported)
    years_tail = mass_remaining / ELEVATOR_RATE_YEAR
    return rocket_active_years + years_tail, ELEVATOR_CAPEX + (TARGET_MASS * ELEVATOR_OPEX_UNIT) + (rocket_launches_count * ROCKET_COST_PER_LAUNCH) + rocket_fixed_cost

# 计算 B 方案 (纯火箭)
def calculate_rocket_only():
    mass = 0; cost = 0; t = 0
    while mass < TARGET_MASS:
        n = logistic_launches_at_year(t)
        mass += n * ROCKET_PAYLOAD
        cost += (n * ROCKET_COST_PER_LAUNCH) + ROCKET_FIXED_YEARLY
        t += 1
    return t, cost

# ==========================================
# 2. 生成数据与寻找最优点
# ==========================================
rocket_usage_inputs = np.arange(0, 150, 0.5) 
x_curve, y_curve = [], []

for r in rocket_usage_inputs:
    d, c = calculate_outcome(r)
    x_curve.append(d)
    y_curve.append(c/1e12)

# 转换为数组并排序
x = np.array(x_curve)
y = np.array(y_curve)
idx = np.argsort(x)
x, y = x[idx], y[idx]

# 寻找帕累托最优 Knee Point (距离原点最近)
x_norm = (x - x.min()) / (x.max() - x.min())
y_norm = (y - y.min()) / (y.max() - y.min())
best_idx = np.argmin(np.sqrt(x_norm**2 + y_norm**2))
time_opt, cost_opt = x[best_idx], y[best_idx]

# B 方案数据
time_b_raw, cost_b_raw = calculate_rocket_only()
time_b, cost_b = time_b_raw, cost_b_raw / 1e12

# A 方案数据 (曲线最右端)
time_a, cost_a = x[-1], y[-1]

# ==========================================
# 3. 极简绘图 (Clean Style)
# ==========================================
fig, ax = plt.subplots(figsize=(10, 6))

# 画主曲线 (深蓝色，专业感)
ax.plot(x, y, color='#0052cc', linewidth=3, label='Scenario C Frontier (Hybrid)', zorder=1)

# --- 绘制三个关键点 ---

# 1. 标记 A (纯电梯)
ax.scatter(time_a, cost_a, color='green', s=150, zorder=5, edgecolors='white', linewidth=1.5)
ax.text(time_a, cost_a - 8, 
        f'Point A (Elevator)\n({time_a:.1f}y, ${cost_a:.1f}T)', 
        color='green', fontweight='bold', ha='center', fontsize=10,
        bbox=dict(facecolor='white', edgecolor='none', alpha=0.8))

# 2. 标记 B (纯火箭)
ax.scatter(time_b, cost_b, color='red', marker='X', s=180, zorder=5, edgecolors='black')
ax.text(time_b, cost_b + 5, 
        f'Point B (Rocket Only)\n({time_b:.1f}y, ${cost_b:.1f}T)', 
        color='#d62728', fontweight='bold', ha='center', fontsize=10)

# 3. 标记 C (最优)
ax.scatter(time_opt, cost_opt, color='gold', marker='*', s=350, zorder=10, edgecolors='black')
# 用箭头标注，防止字挤在一起
ax.annotate(f'Optimal Point C\n({time_opt:.1f}y, ${cost_opt:.1f}T)', 
            xy=(time_opt, cost_opt), xytext=(time_opt+25, cost_opt+15),
            color='#b38f00', fontweight='bold', fontsize=11,
            arrowprops=dict(facecolor='black', arrowstyle='->', connectionstyle="arc3,rad=.2"),
            bbox=dict(facecolor='white', edgecolor='#b38f00', boxstyle='round,pad=0.3'))

# --- 辅助线 (虚线显示坐标) ---
# 给最优点 C 加虚线
ax.vlines(time_opt, 0, cost_opt, colors='gray', linestyles='--', alpha=0.4)
ax.hlines(cost_opt, 0, time_opt, colors='gray', linestyles='--', alpha=0.4)

# ==========================================
# 4. 装饰与输出
# ==========================================
ax.set_xlim(40, 200)
ax.set_ylim(0, 100)
ax.set_xlabel('Project Duration (Years)', fontsize=12, fontweight='bold')
ax.set_ylabel('Total Cost (Trillion USD)', fontsize=12, fontweight='bold')
ax.set_title('Cost-Duration Trade-off Analysis', fontsize=14, pad=15)

ax.grid(True, linestyle=':', linewidth=0.5, alpha=0.7)
ax.legend(loc='lower left', frameon=True)

plt.tight_layout()
plt.show()