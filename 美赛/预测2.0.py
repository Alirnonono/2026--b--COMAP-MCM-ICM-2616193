import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
years_hist = np.arange(2005, 2025) 
launches_hist = np.array([66,68,69,78,74,84,78,81,92,87,85,91,114,102,114,146,186,223,264,329])
x_data = years_hist - years_hist[0] 
y_data = launches_hist
def logistic_model(x, L, k, x0):
    return L / (1 + np.exp(-k * (x - x0)))
p0_guess = [10000, 0.15, 45] 
try:
    popt, pcov = curve_fit(logistic_model, x_data, y_data, 
                           p0=p0_guess, 
                           bounds=([max(y_data), 0.01, 10], [100000, 1.0, 100]), 
                           maxfev=50000)
    success = True
except RuntimeError:
    success = False
if not success:
    FIXED_L = 5000
    def fixed_logistic(x, k, x0):
        return FIXED_L / (1 + np.exp(-k * (x - x0)))
    try:
        popt_fixed, _ = curve_fit(fixed_logistic, x_data, y_data, 
                                  p0=[0.15, 30], 
                                  maxfev=50000)
        popt = [FIXED_L, popt_fixed[0], popt_fixed[1]]
        success = True
    except:
        print("no")
if success:
    years_future = np.arange(2024, 2051)
    x_future = years_future - years_hist[0]
    y_pred = logistic_model(x_future, *popt)
    plt.figure(figsize=(10, 6))
    plt.scatter(years_hist, launches_hist, s=2,color='black', label='Historical Data')
    plt.plot(years_future, y_pred, '#78ccf6', linewidth=2, label=f'Logistic Prediction )')
    x_long = np.arange(0, 100)
    y_long = logistic_model(x_long, *popt)
    plt.plot(years_hist[0]+x_long, y_long, '#78ccf6', alpha=0.5, linewidth=2,label='Long-term Trend')
    plt.grid(True, alpha=0.5)
    plt.legend()
    plt.title("Rocket Launch Frequency Prediction")
    plt.show()