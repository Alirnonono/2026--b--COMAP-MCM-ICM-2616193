import numpy as np
import matplotlib.pyplot as plt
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
NUM_BASES = 10
PROB_ROCKET_FAIL = 0.015
BASE_RECOVERY_MONTHS = 1
PROB_ELEVATOR_BREAK = 0.002
PROB_ELEVATOR_SHAKE = 0.05
EFFICIENCY_SHAKE = 0.7
REPAIR_MONTHS = 6
def run_simulation(rocket_plan_years, risk_mode=False):
    current_mass = 0
    current_cost = ELEVATOR_CAPEX
    month = 0
    bases_grounded_timer = np.zeros(NUM_BASES)
    elevator_repair_timer = 0
    while current_mass < TARGET_MASS:
        t_year = month / 12
        actual_rocket_mass = 0
        if t_year < rocket_plan_years:
            yearly_capacity = PHYSICAL_LIMIT / (1 + np.exp(-K_LOG * (t_year - X0_LOG)))
            monthly_per_base = yearly_capacity / 12 / NUM_BASES
            if month % 12 == 0: current_cost += ROCKET_FIXED_YEARLY
            for i in range(NUM_BASES):
                if risk_mode and bases_grounded_timer[i] > 0:
                    bases_grounded_timer[i] -= 1
                    continue
                n_launch = int(monthly_per_base)
                if n_launch > 0:
                    fails = 0
                    if risk_mode:
                        fails = np.random.binomial(n_launch, PROB_ROCKET_FAIL)
                        if fails > 0: bases_grounded_timer[i] = BASE_RECOVERY_MONTHS
                    success = n_launch - fails
                    actual_rocket_mass += success * ROCKET_PAYLOAD
                    current_cost += n_launch * ROCKET_COST_PER_LAUNCH 
        monthly_cap = ELEVATOR_RATE_YEAR / 12
        actual_elevator_mass = monthly_cap
        if risk_mode:
            if elevator_repair_timer > 0:
                elevator_repair_timer -= 1
                actual_elevator_mass = monthly_cap * 0.33
            else:
                r = np.random.random()
                if r < PROB_ELEVATOR_BREAK:
                    elevator_repair_timer = REPAIR_MONTHS
                    current_cost += 5_000_000_000 
                    actual_elevator_mass = monthly_cap * 0.33
                elif r < (PROB_ELEVATOR_BREAK + PROB_ELEVATOR_SHAKE):
                    actual_elevator_mass = monthly_cap * EFFICIENCY_SHAKE
        
        current_cost += actual_elevator_mass * ELEVATOR_OPEX_UNIT
        current_mass += actual_rocket_mass + actual_elevator_mass
        month += 1
        if month > 4800: break 
    return month/12, current_cost/1e12
rocket_duration_samples = np.arange(0, 125, 5)
ideal_x, ideal_y = [], []
risk_mean_x, risk_mean_y = [], []
for r_years in rocket_duration_samples:
    t_ideal, c_ideal = run_simulation(r_years, risk_mode=False)
    ideal_x.append(t_ideal)
    ideal_y.append(c_ideal)
    temp_t, temp_c = [], []
    for _ in range(400):
        t, c = run_simulation(r_years, risk_mode=True)
        temp_t.append(t)
        temp_c.append(c)
    risk_mean_x.append(np.mean(temp_t))
    risk_mean_y.append(np.mean(temp_c))
i_x, i_y = np.array(ideal_x), np.array(ideal_y)
norm_i = np.sqrt(((i_x-i_x.min())/(i_x.max()-i_x.min()))**2 + ((i_y-i_y.min())/(i_y.max()-i_y.min()))**2)
best_ideal_idx = np.argmin(norm_i)
r_x, r_y = np.array(risk_mean_x), np.array(risk_mean_y)
norm_r = np.sqrt(((r_x-i_x.min())/(i_x.max()-i_x.min()))**2 + ((r_y-i_y.min())/(i_y.max()-i_y.min()))**2)
best_risk_idx = np.argmin(norm_r)
fig, ax = plt.subplots(figsize=(12, 7))
ax.plot(ideal_x, ideal_y, color='gray', linestyle='--', linewidth=2, label='Ideal Frontier (Deterministic)')
ax.scatter(ideal_x[best_ideal_idx], ideal_y[best_ideal_idx], color='gray', s=100, marker='o')
ax.plot(risk_mean_x, risk_mean_y, color='#FFD180', linewidth=3, label='Real-World Frontier (Risk-Adjusted Mean)')
ax.scatter(risk_mean_x[best_risk_idx], risk_mean_y[best_risk_idx], color='#FFD180', s=200, marker='*', zorder=10, label='Robust Optimal Strategy')
for i in range(0, len(ideal_x), 4):
    ax.annotate("", xy=(risk_mean_x[i], risk_mean_y[i]), xytext=(ideal_x[i], ideal_y[i]),
                arrowprops=dict(arrowstyle="->", color='black', alpha=0.3))
label_text = (f'Robust Opt.\n'
              'Stop Rockets at Year 90\n'  
              f'(End: {risk_mean_x[best_risk_idx]:.1f}y, ${risk_mean_y[best_risk_idx]:.1f}T)')

ax.text(risk_mean_x[best_risk_idx]+5, risk_mean_y[best_risk_idx]+2, 
        label_text, 
        color='#FFD180', fontweight='bold', fontsize=10)
ax.set_xlabel('Project Duration (Years)', fontsize=12)
ax.set_ylabel('Total Cost (Trillion USD)', fontsize=12)
ax.grid(True, alpha=0.5)
ax.legend()
plt.tight_layout()
plt.show()