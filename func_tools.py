import math
import re

import numpy as np
from func_time_convert import gpst2time, time2epoch

pos_thhy = [-2172168.648, 4386003.414, 4076150.969]
pi = 3.1415926536

class analysis_result():
    def __init__(self):
        self.error_enu = None
        self.epoch_rt = None
        self.epoch_rtk = None
        self.epoch_comrt = None
        self.epoch_comrtk = None
        self.user_rtpos = None
        self.user_rtkpos = None

class rt_pos():
    def __init__(self):
        self.UTC = None
        self.llh = np.zeros(3)
        self.xyz = np.zeros(3)
        self.route = None # 0=NPA；1=APV-I；2=LPV-200
        self.freq = None
        self.alg = None  # S:SF BDSBAS R:RAIM D:DFMC BDSBAS A:ARAIM P:SPP
        self.satnum = None
        self.HPL = None
        self.VPL = None
        self.status = None  # S（安全）、C（完好性不可用）、U（导航告警）、V（导航状态无效）
        self.HDOP = None
        self.VDOP = None
        self.PDOP = None


class rtk_pos():
    def __init__(self):
        self.gpstweek = None
        self.gpstsec = None
        self.UTC = None
        self.llh = np.zeros(3)
        self.xyz = np.zeros(3)
        self.Q = None


def UTC2SEC(UTC):
    sec = UTC % 100
    UTC = UTC // 100
    min = UTC % 100
    UTC = UTC // 100
    hour = UTC

    return hour * 3600 + min * 60 + sec


def read_rtpos(RT_relpath):
    index = 0
    cnt = 0
    user_rtpos = [rt_pos() for _ in range(172800)]
    with open(RT_relpath, 'r') as file:
        while True:
            line = file.readline()
            if not line:
                break
            parts = re.split(r'[,*]', line)
            if parts[0] == '$PBH1':
                user_rtpos[index].UTC = UTC2SEC(int(float(parts[1])))
                lat_flag = 1 if parts[3] == 'N' else -1
                if parts[3] != 'N':
                    print(parts[3])
                lat = lat_flag * int(parts[2][0:2]) + float(parts[2][2:10]) / 60
                lon_flag = 1 if parts[5] == 'E' else -1
                lon = lon_flag * int(parts[4][0:3]) + float(parts[4][3:11]) / 60
                Height = float(parts[6])

                user_rtpos[index].llh = [lat, lon, Height]
                user_rtpos[index].xyz = llh2ecef([lat, lon, Height])
            elif parts[0] == '$PBH2':
                UTC2 = UTC2SEC(int(float(parts[1])))
                if UTC2 != user_rtpos[index].UTC:
                    user_rtpos[index].UTC = UTC2
                if user_rtpos[index].UTC == 0:
                    cnt += 1
                user_rtpos[index].UTC += cnt * 86400
                user_rtpos[index].route = int(parts[8]) # 0=NPA；1=APV-I；2=LPV-200
                user_rtpos[index].freq = parts[9][0]
                user_rtpos[index].alg = parts[9][1]
                numbers = re.findall(r'\d+', parts[10])
                user_rtpos[index].satnum = [int(numbers[i]) for i in range(3)]
                user_rtpos[index].HPL = float(parts[11])
                user_rtpos[index].VPL = float(parts[13])
                if user_rtpos[index].HPL == 0:
                    user_rtpos[index].HPL = np.nan
                if user_rtpos[index].VPL == 0:
                    user_rtpos[index].VPL = np.nan
                user_rtpos[index].status = parts[15]
                user_rtpos[index].PDOP = float(parts[16])
                user_rtpos[index].HDOP = float(parts[17])
                user_rtpos[index].VDOP = float(parts[18])

                index += 1
            else:
                pass
        return user_rtpos[0:index], index


def read_rtkpos(root):
    index = 0
    user_rtkpos = [rtk_pos() for _ in range(172800)]
    cnt = 0
    with (open(root, 'rb') as file):
        while True:
            line = file.readline()
            if not line:
                break
            if line[0] <= 57 and line[0] >= 48:
                week = int(line[0:4])
                tow = int(float(line[5:15]))
                Q = int(line[63:64])
                UNIX_time = gpst2time(week, tow)
                epoch_time = time2epoch(UNIX_time)
                UTC = epoch_time[3] * 3600 + epoch_time[4] * 60 + epoch_time[5]

                if UTC == 0:
                    cnt += 1
                UTC += cnt * 86400
                user_rtkpos[index].gpstweek = week
                user_rtkpos[index].gpstsec = tow
                user_rtkpos[index].UTC = UTC
                user_rtkpos[index].xyz[0] = (float(line[17:30]))
                user_rtkpos[index].xyz[1] = (float(line[33:45]))
                user_rtkpos[index].xyz[2] = (float(line[48:60]))
                user_rtkpos[index].llh = ecef2llh(user_rtkpos[index].xyz)
                user_rtkpos[index].llh[0] = user_rtkpos[index].llh[0] * 180 / pi
                user_rtkpos[index].llh[1] = user_rtkpos[index].llh[1] * 180 / pi

                user_rtkpos[index].Q = Q

                index += 1
    return user_rtkpos[0:index], index


def read_gnss(root):
    index = 0
    user_rtkpos = [rtk_pos() for _ in range(172800)]
    cnt = 0
    with (open(root, 'rb') as file):
        while True:
            line = file.readline()
            if not line:
                break
            if line[0] <= 57 and line[0] >= 48:
                week = int(line[0:4])
                tow = float(line[11:20])
                if tow - int(tow) > 1e-3:
                    continue
                tow = int(tow)
                UNIX_time = gpst2time(week, tow)
                epoch_time = time2epoch(UNIX_time)
                UTC = epoch_time[3] * 3600 + epoch_time[4] * 60 + epoch_time[5]

                if UTC == 0:
                    cnt += 1
                UTC += cnt * 86400
                user_rtkpos[index].gpstweek = week
                user_rtkpos[index].gpstsec = tow
                user_rtkpos[index].UTC = UTC
                user_rtkpos[index].xyz[0] = (float(line[62:74]))
                user_rtkpos[index].xyz[1] = (float(line[76:87]))
                user_rtkpos[index].xyz[2] = (float(line[89:100]))
                user_rtkpos[index].llh = ecef2llh(user_rtkpos[index].xyz)
                user_rtkpos[index].llh[0] = user_rtkpos[index].llh[0] * 180 / pi
                user_rtkpos[index].llh[1] = user_rtkpos[index].llh[1] * 180 / pi

                user_rtkpos[index].Q = 0

                index += 1
    return user_rtkpos[0:index], index

def ecef2enu(station_xyz, satellite_xyz):
    llh = ecef2llh(station_xyz)
    lat = llh[0]  # 纬度
    lon = llh[1]  # 经度
    base_line = [0, 0, 0]

    i = 0
    for i in range(3):
        base_line[i] = satellite_xyz[i] - station_xyz[i]

    E = (-math.sin(lon)) * base_line[0] + math.cos(lon) * base_line[1]
    N = (-math.sin(lat) * math.cos(lon)) * base_line[0] - math.sin(lat) * math.sin(lon) * base_line[1] + math.cos(lat) * \
        base_line[2]
    U = (math.cos(lat) * math.cos(lon)) * base_line[0] + math.cos(lat) * math.sin(lon) * base_line[1] + math.sin(lat) * \
        base_line[2]

    enu = [E, N, U]
    return enu


def ecef2llh(station_xyz):
    # 输出llh单位是弧度
    a = 6378137.0000
    f = 1 / 298.257222101
    b = a - a * f
    X = station_xyz[0]
    Y = station_xyz[1]
    Z = station_xyz[2]
    e2 = f * (2 - f)
    e_2 = (a * a - b * b) / (b * b)

    lon = math.atan(Y / X)
    if (X < 0) and (Y >= 0):
        lon = math.pi + lon
    elif (X < 0) and (Y < 0):
        lon = lon - math.pi
    else:
        pass
    p = math.sqrt(X * X + Y * Y)
    u = math.atan(Z * a / p / b)
    for i in range(5):
        lat = math.atan((Z + e_2 * b * math.sin(u) ** 3) / (p - e2 * a * math.cos(u) ** 3))
        u = math.atan(b * math.tan(lat) / a)
    N = a / (math.sqrt(1 - e2 * math.sin(lat) ** 2))
    h = p / math.cos(lat) - N

    LLH = [lat, lon, h]

    # '''LLH2ECEF'''
    # x = (N + h) * math.cos(lat) * math.cos(lon)
    # y = (N + h) * math.cos(lat) * math.sin(lon)
    # z = (N * (1 - e2) + h) * math.sin(lat)
    #
    # xyz = [x, y, z]
    return LLH


def getPE95(e, n, u):
    accuracy_level_95 = 95
    accuracy_level_999 = 99.9
    accuracy_level_99999 = 99.999

    h = np.sqrt(e ** 2 + n ** 2)
    h0 = h[~np.isnan(h)]  # 消除NAN
    h_index = np.argsort(h0)  # 将h0中的元素从小到大排列，提取其对应的index(索引)，然后输出到h_index
    h_sorted = h0[h_index]  # 从小到大排列
    idxh95 = int(len(h0) * float(accuracy_level_95) / 100)
    HPE95 = h_sorted[idxh95]
    idxh999 = int(len(h0) * float(accuracy_level_999) / 100)
    HPE999 = h_sorted[idxh999]
    idxh99999 = int(len(h0) * float(accuracy_level_99999) / 100)
    HPE99999 = h_sorted[idxh99999]
    print("95%水平定位误差：", HPE95)
    print("99.9%水平定位误差：", HPE999)
    print("99.999%水平定位误差：", HPE99999)

    u0 = u[~np.isnan(u)]  # 消除NAN
    u0 = np.sqrt(u0 ** 2)
    u_index = np.argsort(u0)  # 将h0中的元素从小到大排列，提取其对应的index(索引)，然后输出到h_index
    u_sorted = u0[u_index]  # 从小到大排列
    idxu95 = int(len(h0) * float(accuracy_level_95) / 100)
    UPE95 = u_sorted[idxu95]
    idxu999 = int(len(u0) * float(accuracy_level_999) / 100)
    UPE999 = u_sorted[idxu999]
    idxu99999 = int(len(u0) * float(accuracy_level_99999) / 100)
    UPE99999 = u_sorted[idxu99999]
    print("95%垂直定位误差：", UPE95)
    print("99.9%垂直定位误差：", UPE999)
    print("99.999%垂直定位误差：", UPE99999)

    return HPE95, UPE95


def llh2ecef(station_llh):
    # 输入llh单位是度
    # WGS84常数
    a = 6378137.0  # 长半轴，单位：米
    f = 1 / 298.257223563  # 扁率
    e_sq = 2 * f - f ** 2  # 第一偏心率平方

    # 将纬度和经度从度转换为弧度
    lat_rad = math.radians(station_llh[0])
    lon_rad = math.radians(station_llh[1])
    alt = station_llh[2]

    # 计算椭球的曲率半径
    N = a / math.sqrt(1 - e_sq * math.sin(lat_rad) ** 2)

    # 计算ECEF坐标
    X = (N + alt) * math.cos(lat_rad) * math.cos(lon_rad)
    Y = (N + alt) * math.cos(lat_rad) * math.sin(lon_rad)
    Z = ((1 - e_sq) * N + alt) * math.sin(lat_rad)

    # llh = ecef2llh([X,Y,Z]) 弧度为结果
    return [X, Y, Z]
