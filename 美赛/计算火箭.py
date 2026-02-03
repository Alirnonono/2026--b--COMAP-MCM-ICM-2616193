import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
years_hist = np.arange(2005, 2025)
launches_hist = np.array([
   66,68,69,78,74,84,78,81,92,87,85,91,114,102,114,146,186,223,264,329
])
x_data = years_hist - years_hist[0]
y_data = launches_hist
TARGET_MASS = 100_000_000  
PAYLOAD = 125            
PHYSICAL_LIMIT = 5000     
def fixed_logistic_model(x, k, x0):

    return PHYSICAL_LIMIT / (1 + np.exp(-k * (x - x0)))
try:
    popt, pcov = curve_fit(fixed_logistic_model, x_data, y_data, 
                           p0=[0.15, 40], 
                           maxfev=10000)
    k_fit, x0_fit = popt
except RuntimeError:
    k_fit, x0_fit = 0.15, 40 
current_year = 2050
accumulated_mass = 0
plot_years = []
plot_launches = []
plot_cumulative = []
while accumulated_mass < TARGET_MASS:
    x_current = current_year - years_hist[0]
    launches_this_year = fixed_logistic_model(x_current, k_fit, x0_fit)
    mass_this_year = launches_this_year * PAYLOAD
    accumulated_mass += mass_this_year
    plot_years.append(current_year)
    plot_launches.append(launches_this_year)
    plot_cumulative.append(accumulated_mass / 1_000_000) 
    if current_year > 2300:
        break  
    current_year += 1
finish_year = current_year - 1
duration = finish_year - 2050
fig, ax1 = plt.subplots(figsize=(10, 6))
color1 = "#FFD180"
ax1.set_xlabel('Year', fontsize=12)
ax1.set_ylabel('Launch count (raunches/year)', color='black', fontsize=12)
ax1.plot(plot_years, plot_launches,color=color1, linestyle='-', linewidth=1, label='Launch count (per year)')
ax1.tick_params(axis='y', labelcolor=color1)
ax1.grid(True, alpha=0.3)
ax2 = ax1.twinx()  
color2 = "#78ccf6"
ax2.set_ylabel('Cumulative Mass Transported (Million Tons)', color='black', fontsize=12)
ax2.plot(plot_years, plot_cumulative, color=color2, linestyle='-', linewidth=1, label='Cumulative Mass')
ax2.tick_params(axis='y', labelcolor=color2)
ax2.axhline(y=100, color='#87c289', linestyle=':', linewidth=3, label='Target (100M Tons)')
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc='center right')
plt.title('Rocket Transport Simulation', fontsize=14)
plt.tight_layout()
plt.show()