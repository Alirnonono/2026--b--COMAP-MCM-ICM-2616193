import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import Normalize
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
    return rocket_active_years + years_tail, ELEVATOR_CAPEX + (TARGET_MASS * ELEVATOR_OPEX_UNIT) + (rocket_launches_count * ROCKET_COST_PER_LAUNCH) + rocket_fixed_cost
rocket_usage_inputs = np.arange(0, 150, 0.5) 
x_raw, y_raw, z_raw = [], [], []
for r in rocket_usage_inputs:
    d, c = calculate_outcome(r)
    x_raw.append(d)
    y_raw.append(c/1e12)
    z_raw.append(r)
x = np.array(x_raw)
y = np.array(y_raw)
z = np.array(z_raw)
idx = np.argsort(x)
x, y, z = x[idx], y[idx], z[idx]
x_norm = (x - x.min()) / (x.max() - x.min())
y_norm = (y - y.min()) / (y.max() - y.min())
distances = np.sqrt(x_norm**2 + y_norm**2)
best_idx = np.argmin(distances)
best_time = x[best_idx]
best_cost = y[best_idx]
best_rocket_years = z[best_idx]
fig, ax = plt.subplots(figsize=(10, 6))
points = np.array([x, y]).T.reshape(-1, 1, 2)
segments = np.concatenate([points[:-1], points[1:]], axis=1)
norm_colors = Normalize(z.min(), z.max())
lc = LineCollection(segments, cmap='turbo', norm=norm_colors)
lc.set_array(z)
lc.set_linewidth(3)
ax.add_collection(lc)
ax.scatter(best_time, best_cost, color='gold', s=150, marker='*', edgecolors='black', zorder=20, label='Knee Point')
ax.annotate(f'{best_time:.0f} Years, ${best_cost:.1f}T\n(Rocket Active: {best_rocket_years}y)', 
            xy=(best_time, best_cost), xytext=(best_time+10, best_cost+10),
            fontsize=12, fontweight='bold', color='#b38f00',
            arrowprops=dict(facecolor='gold', shrink=0.05))
time_b, cost_b = 165, 80 
ax.set_xlim(100, 200)
ax.set_ylim(20, 60)
ax.set_xlabel('Project Duration (Years)', fontsize=12)
ax.set_ylabel('Total Cost (Trillion USD)', fontsize=12)
ax.set_title('Finding the Pareto Optimal Point (The Knee of the Curve)', fontsize=14)
ax.grid(True, linestyle='--', alpha=0.5)
ax.legend(loc='upper right')
plt.tight_layout()
plt.show()