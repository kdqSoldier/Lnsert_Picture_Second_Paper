'''
@Description: 
@Author: QiLan Gao
@Date: 2025-09-24 16:46:31
@LastEditTime: 2025-10-12 12:24:13
@LastEditors: QiLan Gao
'''

def plan_time(eta_pas, mu_gpa, N=5 , min_time=300.0 ,max_time=40000, min_dt_time=1, max_dt_time=20000):
    """
    根据 Maxwell 松弛时间计算模拟总时长与步长 (年)
    参数:
      eta_pas : 粘滞系数 (Pa·s)，如 1e21
      mu_gpa  : 剪切模量 (GPa)，如 60
      N       : 总时长 = max(500年, N*τ)，默认 5
    返回:
      dict: {tau_year, T_end_year, dt_year}
    """
    SEC_PER_YEAR = 365.25 * 24 * 3600.0
    mu_pa = mu_gpa * 1e9           # GPa → Pa
    tau_year = (eta_pas / mu_pa) / SEC_PER_YEAR

    # 总时长：N 倍 τ，至少 500 年
    T_end_year = max(min_time, min(N * tau_year , max_time))

    if eta_pas <= 1e18 :
        min_dt_time = 0.5

    # 步长：0.1*τ，限制在 [1, 20] 年
    dt_year = max(min_dt_time, min(0.005 * tau_year, max_dt_time))


    return {
        "eta_pas":eta_pas,
        "tau_year": tau_year,
        "T_end_year": T_end_year,
        "dt_year": dt_year,
    }

N = 5
# print(plan_time(1e17, 46, N=N))
print(plan_time(1e18, 46, N=N))
print(plan_time(1e19, 46, N=N))
print(plan_time(1e20, 46, N=N))
print(plan_time(1e21, 46, N=N))
print(plan_time(1e22, 46, N=N))
print(plan_time(1e23, 46, N=N))