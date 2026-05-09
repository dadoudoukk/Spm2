import math
from datetime import datetime, timedelta

class STOA_v2:
    # 初始化类
    def __init__(self, lon, lat, vs, tau, u0):
        self.sour_lon = math.radians(abs(lon))
        self.sour_lat = math.radians(abs(lat))
        self.V_s = vs
        if tau > 2.0:
            self.tau = 2
        else:
            self.tau = tau
        self.u_0 = u0 * 1.0e3

        self.F_AD = 1.244 - 6.28e-4 * self.u_0 * 1.e-3
        self.F_PD = 0.85 + 0.2 * math.cos(self.sour_lat) * math.cos(self.sour_lon)
        self.u_0_star = self.u_0 * self.F_AD * self.F_PD
        self.C = 0.283e20
        self.D = 0.52  # hour
        self.omega = 60.  # degree
        self.J_0 = 3.0 / 8
        self.lamda = -0.1808
        self.A = 300.
        self.AU = 1.49598e11
        self.V_s_star = (0.3818 - 3.e-4 * self.V_s * math.sin(self.sour_lon)) * self.V_s + self.V_s
        self.E_s = self.C * self.V_s_star ** 3 * self.omega * (self.tau + self.D)
        self.E_0 = self.E_s / (self.A * self.u_0 ** 2 * 1.e7 * self.AU)
        self.R_0 = 0
        self.V_f = 100 * 1.e3  # unit: m/s

    def transit_time(self, R):
        X = (self.E_0 / self.J_0) * R + (4 * self.lamda ** 2 + 1. / (2 * self.J_0)) * R ** 2
        temp_1 = math.sqrt(4 * self.lamda ** 2 + 1. / (2 * self.J_0))
        temp_2 = 16 * self.lamda ** 2 + 1. / self.J_0
        TT = self.AU * (self.J_0 / self.u_0_star) * (
                4 * self.lamda * (R + 2 * self.E_0 - 2 * self.E_0 * math.log(R + 2 * self.E_0)) +
                2 * math.sqrt(X) -
                (temp_2 * self.E_0 / temp_1) * math.log(
            math.sqrt(X) + (R + 2 * self.E_0) * temp_1 - temp_2 * self.E_0 / (2 * temp_1)) -
                8 * self.lamda * self.E_0 * math.log(
            (math.sqrt(X) + 4 * self.lamda * self.E_0) / (R + 2 * self.E_0) - temp_2 / (8 * self.lamda))
        )
        return TT

    def compute_essi(self, R=1.0):
        V_s_1AU = (-2.0 * self.lamda + math.sqrt(
            4.0 * self.lamda ** 2 + self.E_0 / (self.J_0 * R) + 0.5 / self.J_0)) * self.u_0_star
        return (V_s_1AU - self.u_0) / self.V_f

    def predict(self, R=1.0):
        return (self.transit_time(R) - self.transit_time(self.R_0)) / 3600.


# # 用户需要输入的参数
# Lon = 12     # 经度 Source Location - Longitude  unit:°
# Lat = 2      # 纬度 Source Location - Latitude  unit:°
# vs = 1400   # 激波初始速度 Initial shock speed unit: km/s
# tau = 0.10   # 扰动时间 Initial pulse driving duration time  unit: hour
# u0 = 412      # 背景太阳风速度 Background solar wind speed unit: km/s
# start_time = datetime(1979, 1, 3, 21, 48, 0)  # 格式：年、月、日、时、分、秒


# ESSI_tv = 2.29  # 模型中的ESSI阈值设置
# model = STOA_v2(Lon, Lat, vs, tau, u0)
# essi = model.compute_essi()
# if essi < ESSI_tv:
#     print("ESSI=", essi, ". The Shock is predicted to miss the Earth!")
# else:
#     print("ESSI=", essi, ". The Shock is predicted to encounter the Earth!")
#     arrival_time = model.predict()
#     print("The transit time predicted is ", round(arrival_time,2), "hours!")
#     print(start_time)
#     arrival_datetime = start_time + timedelta(hours=arrival_time)
#     print(arrival_datetime)
#     print("The shock will arrive at the Earth at", arrival_datetime.strftime("%Y-%m-%d %H:%M:%S"))
