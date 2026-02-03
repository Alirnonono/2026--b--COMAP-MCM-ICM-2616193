import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
TARGET_MASS = 100_000_000
ELEVATOR_CAPEX = 30_000_000_000
ELEVATOR_OPEX_UNIT = 220_462.26
ELEVATOR_RATE_YEAR = 179_000 * 3
ROCKET_FIXED_YEARLY = 13_000_000
ROCKET_COST_PER_LAUNCH = 100_000_000
ROCKET_PAYLOAD = 125
PHYSICAL_LIMIT = 5000
K_LOG = 0.15
X0_LOG = 40
EMISSION_PER_LAUNCH_TONS = 8000 
EMISSION_ELEVATOR_FIXED = 10_000_000 
def logistic_launches_at_year(t):
    return PHYSICAL_LIMIT / (1 + np.exp(-K_LOG * (t - X0_LOG)))
def calculate_3d_metrics(rocket_active_years):
    mass_transported = 0
    rocket_launches_count = 0
    rocket_fixed_cost = 0
    for t in range(int(rocket_active_years)):
        n = logistic_launches_at_year(t)
        rocket_launches_count += n
        mass_transported += (n * ROCKET_PAYLOAD) + ELEVATOR_RATE_YEAR
        rocket_fixed_cost += ROCKET_FIXED_YEARLY
        if mass_transported >= TARGET_MASS:
            actual_duration = t + 1
            total_cost = ELEVATOR_CAPEX + (TARGET_MASS * ELEVATOR_OPEX_UNIT) + \
                         (rocket_launches_count * ROCKET_COST_PER_LAUNCH) + rocket_fixed_cost
            total_env = (rocket_launches_count * EMISSION_PER_LAUNCH_TONS) + EMISSION_ELEVATOR_FIXED
            return actual_duration, total_cost, total_env
    rem = max(0, TARGET_MASS - mass_transported)
    tail = rem / ELEVATOR_RATE_YEAR
    total_duration = rocket_active_years + tail
    
    total_cost = ELEVATOR_CAPEX + (TARGET_MASS * ELEVATOR_OPEX_UNIT) + \
                 (rocket_launches_count * ROCKET_COST_PER_LAUNCH) + rocket_fixed_cost
    total_env = (rocket_launches_count * EMISSION_PER_LAUNCH_TONS) + EMISSION_ELEVATOR_FIXED
    
    return total_duration, total_cost, total_env
rocket_usage_inputs = np.arange(0, 150, 0.5)
x_time, y_cost, z_env, c_color = [], [], [], []
for r in rocket_usage_inputs:
    t, c, e = calculate_3d_metrics(r)
    x_time.append(t)
    y_cost.append(c / 1e12)   
    z_env.append(e / 1e8)      
    c_color.append(r)
x = np.array(x_time)
y = np.array(y_cost)
z = np.array(z_env)
colors = np.array(c_color)
xn = (x - x.min()) / (x.max() - x.min())
yn = (y - y.min()) / (y.max() - y.min())
zn = (z - z.min()) / (z.max() - z.min())
dist = np.sqrt(xn**2 + yn**2 + zn**2)
best_idx = np.argmin(dist)
def get_b_metrics():
    mass=0; cost=0; t=0; launches=0
    while mass < TARGET_MASS:
        n = logistic_launches_at_year(t)
        launches += n
        mass += n * ROCKET_PAYLOAD
        cost += (n * ROCKET_COST_PER_LAUNCH) + ROCKET_FIXED_YEARLY
        t += 1
    env = (launches * EMISSION_PER_LAUNCH_TONS) / 1e8
    return t, cost/1e12, env
b_time, b_cost, b_env = get_b_metrics()
fig = plt.figure(figsize=(12, 10))
ax = fig.add_subplot(111, projection='3d')
scatter = ax.scatter(x, y, z, c=colors, cmap='turbo', s=20, alpha=0.8, edgecolors='none',zorder=3)
ax.plot(x, y, zs=0, zdir='z', c='gray', linestyle='--', alpha=0.3)
ax.plot(x, z, zs=100, zdir='y', c='gray', linestyle='--', alpha=0.3)
ax.scatter(x[best_idx], y[best_idx], z[best_idx], color='gold', s=300, marker='*', edgecolors='black', zorder=1, label='Optimal Hybrid')
ax.text(x[best_idx], y[best_idx], z[best_idx]+0.5, 'Optimal Hybrid', fontweight='bold', color='black', zorder=1)
ax.scatter(x[-1], y[-1], z[-1], color='green', s=100, label='Scenario A (Elevator)')
ax.text(x[-1], y[-1], z[-1], 'Scenario A', fontweight='bold', color='green')
ax.scatter(b_time, b_cost, b_env, color='red', s=200, marker='X', label='Scenario B (Rocket)')
ax.text(b_time, b_cost, b_env+1, 'Scenario B\n(High Pollution)', fontweight='bold', color='red')
nearest_idx = np.argmin(np.abs(x - b_time))
ax.plot([b_time, x[nearest_idx]], [b_cost, y[nearest_idx]], [b_env, z[nearest_idx]], 'k:', alpha=0.5)
ax.set_xlabel('Time (Years)', fontweight='bold', fontsize=11)
ax.set_ylabel('Cost (Trillion $)', fontweight='bold', fontsize=11)
ax.set_zlabel('Env Impact (100 Mt CO2)', fontweight='bold', fontsize=11)
ax.set_title('Env vs. Cost vs. Time', fontsize=14)
ax.view_init(elev=25, azim=135)
plt.legend()
plt.tight_layout()
plt.show()

print(f"最优点数据: 时间 {x[best_idx]:.1f}年, 成本 {y[best_idx]:.1f}万亿, 排放 {z[best_idx]:.2f}亿吨")
print(f"B方案数据:  时间 {b_time:.1f}年, 成本 {b_cost:.1f}万亿, 排放 {b_env:.2f}亿吨")