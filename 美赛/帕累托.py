import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import ListedColormap, Normalize
TARGET_MASS = 100_000_000
ELEVATOR_CAPEX = 30_000_000_000
ELEVATOR_OPEX_UNIT = 220_462.26
ELEVATOR_RATE_YEAR = 179_000 * 3
ROCKET_FIXED_YEARLY = 13_000_000
ROCKET_COST_PER_LAUNCH = 100_000_000
ROCKET_PAYLOAD = 125
PHYSICAL_LIMIT =5000
K_LOG = 0.15
X0_LOG = 40
def logistic_launches_at_year(t):
    return PHYSICAL_LIMIT / (1 + np.exp(-K_LOG * (t - X0_LOG)))
def calculate_outcome(rocket_active_years):
    mass_transported = 0
    rocket_launches_count = 0
    rocket_fixed_cost = 0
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
    mass_remaining = max(0, TARGET_MASS - mass_transported)
    years_tail = mass_remaining / ELEVATOR_RATE_YEAR
    total_duration = rocket_active_years + years_tail
    total_cost = ELEVATOR_CAPEX + (TARGET_MASS * ELEVATOR_OPEX_UNIT) + \
                 (rocket_launches_count * ROCKET_COST_PER_LAUNCH) + rocket_fixed_cost
                
    return total_duration, total_cost
rocket_usage_inputs = np.arange(0, 150, 0.5) 
x_duration = []
y_cost = []
z_years = [] 
for r_years in rocket_usage_inputs:
    dur, cost = calculate_outcome(r_years)
    x_duration.append(dur)
    y_cost.append(cost / 1e12) 
    z_years.append(r_years)
x = np.array(x_duration)
y = np.array(y_cost)
z = np.array(z_years)
sort_idx = np.argsort(x)
x = x[sort_idx]
y = y[sort_idx]
z = z[sort_idx]
fig, ax = plt.subplots(figsize=(10, 6))
points = np.array([x, y]).T.reshape(-1, 1, 2)
segments = np.concatenate([points[:-1], points[1:]], axis=1)
ax.scatter(165, 80, color='red', marker='X', s=200, zorder=10, label='Scenario B')
time_b=165
cost_b=80
ax.annotate(f'Scenario B (Rocket Only)\n{int(time_b)} Years, ${cost_b:.1f}T\n(INEFFICIENT)', 
            xy=(time_b, cost_b), xytext=(time_b-10, cost_b+10),
            fontsize=11, fontweight='bold', color='#d62728',
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#d62728", alpha=0.9),
            arrowprops=dict(arrowstyle="->", color='#d62728'))
norm = Normalize(z.min(), z.max())
lc = LineCollection(segments, cmap='turbo', norm=norm)
lc.set_array(z)
lc.set_linewidth(4) 
lc.set_alpha(0.9) 
line = ax.add_collection(lc)
idx_a = -1 
ax.scatter(x[idx_a], y[idx_a], color='green', s=100, edgecolors='white', zorder=10)
ax.annotate(f'Scenario A (Elevator Only)\n{int(x[idx_a])} Years', 
            xy=(x[idx_a], y[idx_a]), xytext=(x[idx_a]-25, y[idx_a]-5),
            fontsize=10, fontweight='bold', color='green',
            arrowprops=dict(arrowstyle="->", color='green'))
target_rocket_years = 50
idx_c = (np.abs(z - target_rocket_years)).argmin()
ax.scatter(x[idx_c], y[idx_c], color="#0044cc", s=150, edgecolors='white', linewidth=2, zorder=10)
ax.annotate(f'Optimal Scenario C\n(Rocket Active: {int(z[idx_c])} yrs)', 
            xy=(x[idx_c], y[idx_c]), xytext=(x[idx_c]+20, y[idx_c]+15),
            fontsize=11, fontweight='bold', color='#0044cc',
            arrowprops=dict(facecolor='#0044cc', shrink=0.05))
idx_fast = 0
ax.scatter(x[idx_fast], y[idx_fast], color='red', s=100, edgecolors='white', zorder=10)
ax.annotate('Maximum Speed\n(Exponential Cost)', 
            xy=(x[idx_fast], y[idx_fast]), xytext=(x[idx_fast]+20, y[idx_fast]-5),
            fontsize=9, color='#808543', alpha=0.8,
            arrowprops=dict(arrowstyle="->", color='red', alpha=0.8))
ax.set_xlim(100, 200)
ax.set_ylim(0, 100)
ax.set_xlabel('Total Project Duration (Years)', fontsize=12, fontweight='bold')
ax.set_ylabel('Total Cost (Trillion USD)', fontsize=12, fontweight='bold')
ax.set_title('Strategic Trade-off: Duration vs. Cost', fontsize=15, pad=15)
ax.grid(True, which='major', linestyle='--', linewidth=0.5, alpha=0.6)
ax.minorticks_on()
ax.grid(True, which='minor', linestyle=':', linewidth=0.3, alpha=0.4)
plt.tight_layout()
plt.show()