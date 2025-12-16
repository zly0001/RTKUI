# -*- coding:utf-8 -*-
# __Author__ = mky
import datetime
import math
import numpy as np
import os
import pickle
# import globalvar as gl
# from func_iono_nequick import compute_galileo_ionospheric


def ecef2llh(station_xyz):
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

    '''LLH2ECEF'''
    x = (N + h) * math.cos(lat) * math.cos(lon)
    y = (N + h) * math.cos(lat) * math.sin(lon)
    z = (N * (1 - e2) + h) * math.sin(lat)

    xyz = [x, y, z]
    return LLH


def ecef2enu(station_xyz, satellite_xyz):
    llh = ecef2llh(station_xyz)
    lat = llh[0]  # 纬度
    lon = llh[1]  # 经度
    base_line = [0, 0, 0]

    i = 0
    for i in range(3):
        base_line[i] = satellite_xyz[i] - station_xyz[i]

    E = (-math.sin(lon)) * base_line[0] + math.cos(lon) * base_line[1]
    N = (-math.sin(lat) * math.cos(lon)) * base_line[0] - math.sin(lat) * math.sin(lon) * base_line[1] + math.cos(lat) * base_line[2]
    U = (math.cos(lat) * math.cos(lon)) * base_line[0] + math.cos(lat) * math.sin(lon) * base_line[1] + math.sin(lat) * base_line[2]

    enu = [E, N, U]
    return enu


def get_e_a(station_xyz, satellite_xyz):
    base_enu = ecef2enu(station_xyz, satellite_xyz)
    seita = base_enu[2] / (math.sqrt(base_enu[0] ** 2 + base_enu[1] ** 2 + base_enu[2] ** 2))
    E = math.asin(seita)
    A = math.atan(abs(base_enu[0] / base_enu[1]))
    if base_enu[1] > 0:
        if base_enu[0] > 0:
            pass
        else:
            A = 2 * math.pi - A
    elif base_enu[0] > 0:
        A = math.pi - A
    else:
        A = math.pi + A

    EA = [E, A]
    return EA


def get_time(a, sat_type):
    if sat_type == 'C':
        # 与BDS标准时的时差
        # receive_time = (datetime.datetime(a[0], a[1], a[2], a[3], a[4], a[5]) - datetime.datetime(2006, 1, 1, 0, 0, 0)).total_seconds()
        receive_time = (datetime.datetime(a[0], a[1], a[2], a[3], a[4], a[5]) - datetime.datetime(1980, 1, 6, 0, 0,
                                                                                                  0)).total_seconds()
    else:
        receive_time = (datetime.datetime(a[0], a[1], a[2], a[3], a[4], a[5]) - datetime.datetime(1980, 1, 6, 0, 0,
                                                                                                  0)).total_seconds()
    return receive_time


def is_leap_year(year):
    if ((year % 4) == 0 and (year % 100) != 0) or ((year % 400) == 0):
        result = 1
    else:
        result = 0
    return result


def doy_to_day(year, doy):
    month_common = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335, 366]
    month_leap = [1, 32, 61, 92, 122, 153, 183, 214, 245, 275, 306, 336, 367]
    leap_year = is_leap_year(year)
    if leap_year == 0:
        month_day = month_common
    else:
        month_day = month_leap

    for number in range(len(month_day)):
        if (doy - month_day[number]) < 0:
            month = number
            break
        else:
            month = 0

    day = doy - month_day[month - 1] + 1
    return [month, day]


def day_to_doy(year, month, day):
    month_common = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335, 366]
    month_leap = [1, 32, 61, 92, 122, 153, 183, 214, 245, 275, 306, 336, 367]
    leap_year = is_leap_year(year)
    if leap_year == 0:
        month_day = month_common
    else:
        month_day = month_leap
    doy_mon = month_day[month - 1]
    dot_day = day - 1
    doy = doy_mon + dot_day
    return doy


def get_doy2mth(year, doy):
    month_leapyear = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    month_notleap = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

    if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0):
        for i in range(0, 12):
            if doy > month_leapyear[i]:
                doy -= month_leapyear[i]
                continue
            if doy <= month_leapyear[i]:
                month = i + 1
                day = doy
                break
    else:
        for i in range(0, 12):
            if doy > month_notleap[i]:
                doy -= month_notleap[i]
                continue
            if doy <= month_notleap[i]:
                month = i + 1
                day = doy
                break
    return month


def get_dow(nav_file):
    prn_len = len(nav_file)
    for i in range(prn_len):
        nav_data = nav_file[i]
        if len(nav_data) == 0:
            pass
        elif len(nav_data) == 1 and len(nav_data[0]) == 0:
            pass
        else:
            b_len = len(nav_data)  #一颗卫星的星历
            for j in range(b_len):
                aa = nav_data[j]
                if aa[0] == 0:
                    pass
                else:
                    a = datetime.datetime(int(aa[0]), int(aa[1]), int(aa[2]), int(aa[3]), int(aa[4]), int(aa[5]))
                    b = a.utctimetuple()
                    dow = (b.tm_wday + 1) % 7  # day in week
                    return dow
    return 0


def cal_reduce(a):
    num = 1
    if a == 0:
        num = 1
    else:
        for i in range(1, a + 1):
            num = num * i
    return num


def time_to_mjd_int(epoch):
    t0 = datetime.datetime(1858, 11, 17, 0, 0, 0)
    t1 = datetime.datetime(2006, 1, 1, 0, 0, 0)
    delta_t = (t1 - t0).total_seconds()
    total = delta_t + epoch
    mjd_day_int = math.floor(total / 86400)
    start = mjd_day_int * 86400
    if start <= total < (start + 3600 * 2):
        end = start + 3600 * 1
    elif (start + 3600 * 2) <= total < (start + 3600 * 4):
        end = start + 3600 * 3
    elif (start + 3600 * 4) <= total < (start + 3600 * 6):
        end = start + 3600 * 5
    elif (start + 3600 * 6) <= total < (start + 3600 * 8):
        end = start + 3600 * 7
    elif (start + 3600 * 8) <= total < (start + 3600 * 10):
        end = start + 3600 * 9
    elif (start + 3600 * 10) <= total < (start + 3600 * 12):
        end = start + 3600 * 11
    elif (start + 3600 * 12) <= total < (start + 3600 * 14):
        end = start + 3600 * 13
    elif (start + 3600 * 14) <= total < (start + 3600 * 16):
        end = start + 3600 * 15
    elif (start + 3600 * 16) <= total < (start + 3600 * 18):
        end = start + 3600 * 17
    elif (start + 3600 * 18) <= total < (start + 3600 * 20):
        end = start + 3600 * 19
    elif (start + 3600 * 20) <= total < (start + 3600 * 22):
        end = start + 3600 * 21
    elif (start + 3600 * 22) <= total < (start + 3600 * 24):
        end = start + 3600 * 23

    mjd_day = end / 86400
    return mjd_day


def cal_a0(epoch, sin_fai, lon, p):
    n = [3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5]
    m = [0, 1, -1, 2, -2, 3, -3, 0, 1, -1, 2, -2, 0, 1, -1, 2, -2]
    Tk = [0, 1, 0.5, 0.33, 14.6, 27.0, 121.6, 182.51, 365.25, 4028.71, 2014.35, 1342.90, 1007.18]
    '''BDGIM非发播系数及预报周期'''
    a_b = [[0 for j in range(2)] for k in range(13)]
    a_b[0] = [
        [-0.61, -1.31, -2.00, -0.03, 0.15, -0.48, -0.40, 2.28, -0.16, -0.21, -0.10, -0.13, 0.21, 0.68, 1.06, 0.00, -0.12],
        [0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00]]
    a_b[1] = [
        [-0.51, -0.43, 0.34, -0.01, 0.17, 0.02, -0.06, 0.30, 0.44, -0.28, -0.31, -0.17, 0.04, 0.39, -0.12, 0.12, 0],
        [0.23, -0.20, -0.31, 0.16, -0.03, 0.02, 0.04, 0.18, 0.34, 0.45, 0.19, -0.25, -0.12, 0.18, 0.40, -0.09, 0.21]]
    a_b[2] = [
        [-0.06, -0.05, 0.06, 0.17, 0.15, 0, 0.11, -0.05, -0.16, 0.02, 0.11, 0.04, 0.12, 0.07, 0.02, -0.14, -0.14],
        [0.02, -0.08, -0.06, -0.11, 0.15, -0.14, 0.01, 0.01, 0.04, -0.14, -0.05, 0.08, 0.08, -0.01, 0.01, 0.11, -0.12]]
    a_b[3] = [
        [0.01, -0.03, 0.01, -0.01, 0.05, -0.03, 0.05, -0.03, -0.01, 0, -0.08, -0.04, 0, -0.02, -0.03, 0, -0.03],
        [0, -0.02, -0.03, -0.05, -0.01, -0.07, -0.03, -0.01, 0.02, -0.01, 0.03, -0.10, 0.01, 0.05, -0.01, 0.04, 0]]
    a_b[4] = [
        [-0.01, 0, 0.01, 0, 0.01, 0, -0.01, -0.01, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, -0.02, 0.01, 0, -0.01, 0.01, 0, -0.02, 0, 0, 0, 0, 0, 0, 0, 0, 0]]
    a_b[5] = [
        [0, 0, 0.03, 0.01, 0.02, 0.01, 0, -0.02, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0.01, 0, 0, 0.01, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]]
    a_b[6] = [
        [-0.19, -0.02, 0.12, -0.10, 0.06, 0, -0.02, -0.08, -0.02, -0.07, 0.01, 0.03, 0.15, 0.06, -0.05, -0.03, -0.10],
        [-0.09, 0.07, 0.03, 0.06, 0.09, 0.01, 0.02, 0, -0.04, -0.02, -0.01, 0.01, -0.10, 0, -0.01, 0.02, 0.05]]
    a_b[7] = [
        [-0.18, 0.06, -0.55, -0.02, 0.09, -0.08, 0, 0.86, -0.18, -0.05, -0.07, 0.04, 0.14, -0.03, 0.37, -0.11, -0.12],
        [0.15, -0.31, 0.13, 0.05, -0.09, -0.03, 0.06, -0.36, 0.08, 0.05, 0.06, -0.02, -0.05, 0.06, -0.20, 0.04, 0.07]]
    a_b[8] = [
        [1.09, -0.14, -0.21, 0.52, 0.27, 0, 0.11, 0.17, 0.23, 0.35, -0.05, 0.02, -0.60, 0.02, 0.01, 0.27, 0.32],
        [0.50, -0.08, -0.38, 0.36, 0.14, 0.04, 0, 0.25, 0.17, 0.27, -0.03, -0.03, -0.32, -0.10, 0.20, 0.10, 0.30]]
    a_b[9] = [
        [-0.34, -0.09, -1.22, 0.05, 0.15, -0.29, -0.17, 1.58, -0.06, -0.15, 0, 0.13, 0.28, -0.08, 0.62, -0.01, -0.04],
        [0, -0.11, -0.22, 0.01, 0.02, -0.03, -0.01, 0.49, -0.03, -0.02, 0.01, 0.02, 0.04, -0.04, 0.16, -0.02, -0.01]]
    a_b[10] = [
        [-0.13, 0.07, -0.37, 0.05, 0.06, -0.11, -0.07, 0.46, 0, -0.04, 0.01, 0.07, 0.09, -0.05, 0.15, -0.01, 0.01],
        [0.05, 0.03, 0.07, 0.02, -0.01, 0.03, 0.02, -0.04, -0.01, -0.01, 0.02, 0.03, 0.02, -0.04, -0.04, -0.01, 0]]
    a_b[11] = [
        [-0.06, 0.13, -0.07, 0.03, 0.02, -0.05, -0.05, 0.01, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0.03, -0.02, 0.04, -0.01, -0.03, 0.02, 0.01, 0.04, 0, 0, 0, 0, 0, 0, 0, 0, 0]]
    a_b[12] = [
        [-0.03, 0.08, -0.01, 0.04, 0.01, -0.02, -0.02, -0.04, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0.04, -0.02, -0.04, 0, -0.01, 0, 0.01, 0.07, 0, 0, 0, 0, 0, 0, 0, 0, 0]]

    '''计算βj'''
    beta_j = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    tp = time_to_mjd_int(epoch+14)
    summary = 0
    for j in range(17):
        for k in range(1, 13):
            wk = 2 * math.pi / Tk[k]
            middle = a_b[k][0][j] * math.cos(wk * tp) + a_b[k][1][j] * math.sin(wk * tp)
            summary = summary + middle
        beta_j[j] = a_b[0][0][j] + summary
        summary = 0
    '''计算Bj'''
    N = [[0 for j in range(6)] for k in range(6)]
    P = [[0 for j in range(6)] for k in range(6)]
    P0 = [[0 for j in range(6)] for k in range(6)]
    B_j = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    A0 = 0
    for i in range(3):
        for j in range(3):
            P[i][j] = p[i][j]

    for i in range(17):
        ni = n[i]
        mi = m[i]
        abs_ni = abs(ni)
        abs_mi = abs(mi)
        if mi == 0:
            fai_0_m = 1
        else:
            fai_0_m = 0
        plus = cal_reduce(abs_ni - abs_mi)
        add = cal_reduce(abs_ni + abs_mi)
        N[abs_ni][abs_mi] = math.sqrt(plus * (2 * abs_ni + 1) * (2 - fai_0_m) / add)

        if abs_ni == abs_mi and abs_ni == 0:
            P[abs_ni][abs_mi] = 1
        elif abs_ni == abs_mi and abs_ni != 0:
            if abs_ni == 1:
                P[abs_ni][abs_mi] = math.sqrt(1 - math.sin(sin_fai) * math.sin(sin_fai))
            elif abs_ni == 2:
                P[abs_ni][abs_mi] = 3 * (1 - math.sin(sin_fai) * math.sin(sin_fai))
            elif abs_ni == 3:
                P[abs_ni][abs_mi] = 15 * (1 - math.sin(sin_fai) * math.sin(sin_fai)) * math.sqrt(1 - math.sin(sin_fai) * math.sin(sin_fai))
            elif abs_ni == 4:
                P[abs_ni][abs_mi] = 7 * 15 * ((1 - math.sin(sin_fai) * math.sin(sin_fai)) ** 2)
            else:
                P[abs_ni][abs_mi] = 9 * 7 * 15 * ((1 - math.sin(sin_fai) * math.sin(sin_fai)) ** 2) * math.sqrt(1 - math.sin(sin_fai) * math.sin(sin_fai))
        elif abs_ni == (abs_mi + 1):
            P[abs_ni][abs_mi] = math.sin(sin_fai) * (2 * abs_mi + 1) * P[abs_mi][abs_mi]
        else:
            P[abs_ni][abs_mi] = ((2 * abs_ni - 1) * math.sin(sin_fai) * P[abs_ni - 1][abs_mi] - (abs_ni + abs_mi - 1) * P[abs_ni - 2][abs_mi]) / (abs_ni - abs_mi)

        P0[abs_ni][abs_mi] = N[abs_ni][abs_mi] * P[abs_ni][abs_mi]
        if mi >= 0:
            B_j[i] = P0[abs_ni][abs_mi] * math.cos(mi * lon)
        else:
            B_j[i] = P0[abs_ni][abs_mi] * math.sin(abs_mi * lon)

        A0 = A0 + B_j[i] * beta_j[i]

    return A0


def cal_ai(sin_fai, lon):
    n = [0, 1, 1, 1, 2, 2, 2, 2, 2]
    m = [0, 0, 1, -1, 0, 1, -1, 2, -2]
    N = [[0 for j in range(3)] for k in range(3)]
    P = [[0 for j in range(3)] for k in range(3)]
    P0 = [[0 for j in range(3)] for k in range(3)]
    A = [0, 0, 0, 0, 0, 0, 0, 0, 0]
    for i in range(9):
        ni = n[i]
        mi = m[i]
        abs_ni = abs(ni)
        abs_mi = abs(mi)
        if abs_mi == 0:
            fai_0_m = 1
        else:
            fai_0_m = 0
        plus = cal_reduce(abs_ni - abs_mi)
        add = cal_reduce(abs_ni + abs_mi)
        N[abs_ni][abs_mi] = math.sqrt(plus * (2 * abs_ni + 1) * (2 - fai_0_m) / add)

        if abs_ni == abs_mi and abs_ni == 0:
            P[abs_ni][abs_mi] = 1
        elif abs_ni == abs_mi and abs_ni != 0:
            if abs_ni == 1:
                P[abs_ni][abs_mi] = math.sqrt(1 - math.sin(sin_fai) * math.sin(sin_fai))
            elif abs_ni == 2:
                P[abs_ni][abs_mi] = 3 * (1 - math.sin(sin_fai) * math.sin(sin_fai))
        elif abs_ni == (abs_mi + 1):
            P[abs_ni][abs_mi] = math.sin(sin_fai) * (2 * abs_mi + 1) * P[abs_mi][abs_mi]
        else:
            P[abs_ni][abs_mi] = ((2 * abs_ni - 1) * math.sin(sin_fai) * P[abs_ni - 1][abs_mi] - (abs_ni + abs_mi - 1) * P[abs_ni - 2][abs_mi]) / (abs_ni - abs_mi)

        P0[abs_ni][abs_mi] = N[abs_ni][abs_mi] * P[abs_ni][abs_mi]
        if mi >= 0:
            A[i] = P0[abs_ni][abs_mi] * math.cos(mi * lon)
        else:
            A[i] = P0[abs_ni][abs_mi] * math.sin(abs_mi * lon)
    return [P, P0, A]


def time_to_mjd(epoch):
    t0 = datetime.datetime(1858, 11, 17, 0, 0, 0)
    t1 = datetime.datetime(2006, 1, 1, 0, 0, 0)
    delta_t = (t1 - t0).total_seconds()
    total = delta_t + epoch
    mjd_day = total / 86400
    delta = mjd_day - math.floor(mjd_day)
    return delta


def read_iono(epoch, iono, f1, iono_flag):
    if iono_flag == 0:  # K8
        if f1 == 1575.42e6:
            day = math.floor(epoch / 86400)
            hour = math.floor((epoch - day * 86400) / 3600)
            bdsa = [0, 0, 0, 0]
            bdsb = [0, 0, 0, 0]
            j = 0
            for i in range(len(iono)):
                if iono[i][4] == hour:
                    if j == 0:
                        bdsa[0] = iono[i][0]
                        bdsa[1] = iono[i][1]
                        bdsa[2] = iono[i][2]
                        bdsa[3] = iono[i][3]
                        j = j + 1
                    elif j == 1:
                        bdsb[0] = iono[i][0]
                        bdsb[1] = iono[i][1]
                        bdsb[2] = iono[i][2]
                        bdsb[3] = iono[i][3]
                        j = 0
                else:
                    j = 0
            return [bdsa, bdsb]
    else:  # BGDIM
        if f1 == 1575.42e6:
            day = math.floor(epoch / 86400)
            hour = math.floor((epoch - day * 86400) / 3600)
            a = [0, 0, 0, 0, 0, 0, 0, 0, 0]
            j = 0
            for i in range(len(iono)):
                if iono[i][3] == hour:
                    if j == 0:
                        a[0] = iono[i][0]
                        a[1] = iono[i][1]
                        a[2] = iono[i][2]
                        j = j + 1
                    elif j == 1:
                        a[3] = iono[i][0]
                        a[4] = iono[i][1]
                        a[5] = iono[i][2]
                        j = j + 1
                    elif j == 2:
                        a[6] = iono[i][0]
                        a[7] = iono[i][1]
                        a[8] = iono[i][2]
                        j = 0
                else:
                    j = 0

            return a


def get_iono_error(station_xyz, E, A, ionospheric_corr, epoch, f1, sat_type_temp):
    if sat_type_temp == 'C':
        R = 6378000
        h = 375000
        h_ion = 400000
        c = 2.99792458e8
        M_lat = 80.27 / 180 * math.pi  # 地磁北极地理纬度/rad
        M_lon = -72.58 / 180 * math.pi  # 地磁北极地理经度/rad
        epoch = epoch - 14
        ipp_lat = 0
        ipp_lon = 0
        '''B1I-K8 model(未修改)'''
        if f1 == 1561.098e6:  # B1I
            '''为用户和穿刺点的地心张角，单位为弧度'''
            fai = math.pi / 2 - E - math.asin(R / (R + h) * math.cos(E))
            '''用户地理纬度、经度、高度'''
            [station_lat, station_lon, station_h] = ecef2llh(station_xyz)
            '''电离层穿刺点的地理纬度、经度/rad'''
            m_lat = math.asin(math.sin(station_lat) * math.cos(fai) + math.cos(station_lat) * math.sin(fai) * math.cos(A))
            m_lon = station_lon + math.asin(math.sin(fai) * math.sin(A) / math.cos(m_lat))
            ipp_lat = m_lat * 180 / math.pi
            ipp_lon = m_lon * 180 / math.pi
            '''a2为白天电离层延迟余弦曲线的幅度'''
            a2 = 0
            for i in range(4):
                if i == 0:
                    middle = ionospheric_corr[0][i]
                elif i == 1:
                    middle = ionospheric_corr[0][i] * (abs(m_lat / math.pi))
                elif i == 2:
                    middle = ionospheric_corr[0][i] * (abs(m_lat / math.pi)) * (abs(m_lat / math.pi))
                elif i == 3:
                    middle = ionospheric_corr[0][i] * (abs(m_lat / math.pi)) * (abs(m_lat / math.pi)) * (abs(m_lat / math.pi))
                a2 = a2 + middle
            if a2 >= 0:
                a2 = a2
            else:
                a2 = 0
            '''a4为余弦曲线的周期，单位为秒'''
            a4 = 0
            for i in range(4):
                a4 = a4 + ionospheric_corr[1][i] * (abs(m_lat / math.pi)) ** i
            if a4 >= 172800:
                a4 = 172800
            elif a4 < 72000:
                a4 = 72000
            else:
                a4 = a4
            '''sec in week'''
            te = epoch % (86400 * 7)
            t = (te + m_lon * 43200 / math.pi) % 86400  # t 是接收机至卫星连线与电离层交点（穿刺点 M）处的地方时/s

            ''' B1I信号的电离层垂直延迟改正'''
            if abs(t - 50400) < (a4 / 4):
                iz_t = 5e-9 + a2 * math.cos(2 * math.pi * (t - 50400) / a4)
            else:
                iz_t = 5e-9
            ''' B1I 信号传播路径上的电离层延迟/s'''
            mf = 1 / (math.sqrt(1 - (R / (R + h) * math.cos(E)) ** 2))
            i_t = iz_t * mf

            i_err = i_t * c
        else:  # B1C or B2a
            '''为用户和穿刺点的地心张角，单位为弧度'''
            fai = math.pi / 2 - E - math.asin(R / (R + h_ion) * math.cos(E))
            '''用户地理纬度、经度、高度'''
            [station_lat, station_lon, station_h] = ecef2llh(station_xyz)
            '''电离层穿刺点的地理纬度、经度/rad'''
            g_lat = math.asin(
                math.sin(station_lat) * math.cos(fai) + math.cos(station_lat) * math.sin(fai) * math.cos(A))
            g_lon = station_lon + math.atan((math.sin(fai) * math.sin(A) * math.cos(station_lat) / (
                        math.cos(fai) - math.sin(station_lat) * math.sin(g_lat))))
            ipp_lat = g_lat * 180 / math.pi  # 电离层穿刺点的地理纬度/°
            ipp_lon = g_lon * 180 / math.pi  # 电离层穿刺点的地理经度/°
            '''地固坐标系下电离层穿刺点的地磁纬度、经度/rad'''
            m_lat = math.asin(
                math.sin(M_lat) * math.sin(g_lat) + math.cos(M_lat) * math.cos(g_lat) * math.cos(g_lon - M_lon))
            sinlon1 = (math.cos(g_lat) * math.sin(g_lon - M_lon)) / math.cos(m_lat)
            coslon1 = -(math.sin(g_lat) - math.sin(M_lat) * math.sin(m_lat)) / (math.cos(M_lat) * math.cos(m_lat))
            m_lon = math.atan2(sinlon1, coslon1)

            '''日固坐标系下电离层穿刺点的地磁纬度、经度/rad'''
            mjd_day = time_to_mjd(epoch)
            S_ion = math.pi * (1 - 2 * mjd_day)
            lat1 = m_lat
            lon1 = m_lon - math.atan2(math.sin(S_ion - M_lon), math.sin(M_lat) * math.cos(S_ion - M_lon))

            '''计算Ai'''
            [p, p0, a] = cal_ai(lat1, lon1)

            '''计算A0'''
            a0 = cal_a0(epoch, lat1, lon1, p)

            '''计算中间过程'''
            ai = ionospheric_corr
            # ai = read_iono(epoch, ionospheric_corr, f1, iono_flag)
            vtec = 0
            for i in range(9):
                vtec = vtec + a[i] * ai[i]

            vtec = vtec + a0
            '''计算Mf'''
            mf = 1 / (math.sqrt(1 - (R / (R + h_ion) * math.cos(E)) ** 2))

            K = 40.28e16 / (f1 * f1)
            '''计算Tion'''
            i_err = mf * K * vtec

            iz_t = K * vtec / c
        return [mf, m_lat, i_err, iz_t, ipp_lat, ipp_lon, 0, 0]  # 倾斜因子 穿刺点地磁纬度 改正值 垂直改正 穿刺点地理纬度 穿刺点地理经度 GPS电离层-1 GPS电离层-2
    elif sat_type_temp == 'G':
        R = 6378136
        h_ion = 350000
        c = 2.99792458e8
        M_lat = 80.27 / 180 * math.pi  # 地磁北极地理纬度/rad
        M_lon = -72.58 / 180 * math.pi  # 地磁北极地理经度/rad
        i_lat = 0
        i_lon = 0
        if f1 == 1575.42e6:  # L1
            [station_lat, station_lon, station_h] = ecef2llh(station_xyz)  # 用户地理纬度、经度、高度 /rad
            '''计算用户纬度、经度/semi-circles'''
            user_lat = station_lat / math.pi  # 用户纬度
            user_lon = station_lon / math.pi  # 用户经度
            '''换算用户-卫星高度角 方位角/semi-circles'''
            E_semi = E / math.pi
            A_semi = A / math.pi
            '''用户位置与电离层交点的地球投影之间的地球中心夹角/semi-circles'''
            fai = 0.0137 / (E_semi + 0.11) - 0.022
            '''计算电离层穿刺点地理纬度、经度/semi-circles'''
            i_lat = user_lat + fai * math.cos(A)
            if abs(i_lat) <= 0.416:
                pass
            elif i_lat > 0.416:
                i_lat = 0.416
            else:
                i_lat = -0.416
            i_lon = user_lon + fai * math.sin(A) / math.cos(i_lat * math.pi)
            '''计算电离层穿刺点地磁纬度/semi-circles'''
            m_lat = i_lat + 0.064 * math.cos((i_lon - 1.617) * math.pi)
            '''计算PER/sec'''
            per = 0
            for n in range(4):
                if n == 0:
                    middle = ionospheric_corr[4]
                elif n == 1:
                    middle = ionospheric_corr[5] * m_lat
                elif n == 2:
                    middle = ionospheric_corr[6] * m_lat * m_lat
                elif n == 3:
                    middle = ionospheric_corr[7] * m_lat * m_lat * m_lat
                per = per + middle
            if per < 72000:
                per = 72000
            '''计算AMP/sec'''
            amp = 0
            for n in range(4):
                if n == 0:
                    middle = ionospheric_corr[0]
                elif n == 1:
                    middle = ionospheric_corr[1] * m_lat
                elif n == 2:
                    middle = ionospheric_corr[2] * m_lat * m_lat
                elif n == 3:
                    middle = ionospheric_corr[3] * m_lat * m_lat * m_lat
                amp = amp + middle
            if amp < 0:
                amp = 0
            '''计算t/sec'''
            t = 43200 * i_lon + epoch
            if t >= 86400:
                int_86400 = math.floor(t / 86400)
                t = t - int_86400 * 86400
            elif t < 0:
                int_86400 = math.floor(t / 86400)
                t = t - int_86400 * 86400
            '''计算x/rad'''
            x = 2 * math.pi * (t - 50400) / per
            '''计算倾斜因子F'''
            F = 1.0 + 16.0 * (0.53 - E_semi) * (0.53 - E_semi) * (0.53 - E_semi)
            '''计算电离层延迟Tion/sec'''
            if abs(x) < 1.57:
                t_ion = F * (5e-9 + amp * (1 - (x * x / 2) + (x * x * x * x) / 24))
            else:
                t_ion = F * 5e-9

            i_err = t_ion * c
            '''计算fpp及tao_iono'''
            fpp = 1 / math.sqrt(1 - (R * math.cos(E) / (R + h_ion)) ** 2)
            m_lat_deg = m_lat * 180
            if abs(m_lat_deg) <= 20:
                tao_iono = 9
            elif abs(m_lat_deg) >= 55:
                tao_iono = 6
            else:
                tao_iono = 4.5
        return [F, m_lat, i_err, t_ion / F, i_lat, i_lon, fpp, tao_iono]  # 倾斜因子 穿刺点地磁纬度 改正值 垂直改正 穿刺点地理纬度 穿刺点地理经度
    # elif sat_type_temp == 'E':
    #     R = 6371200
    #     c = 2.99792458e8
    #     M_lat = 80.27 / 180 * math.pi  # 地磁北极地理纬度/rad
    #     M_lon = -72.58 / 180 * math.pi  # 地磁北极地理经度/rad
    #     ipp_lat = 0
    #     ipp_lon = 0
    #     mth = gl.get_value('mth')
    #     if f1 == 1575.42e6:  # L1
    #         [station_lat, station_lon, station_h] = ecef2llh(station_xyz)  # 用户地理纬度、经度、高度 /rad
    #         '''计算用户纬度、经度/semi-circles'''
    #         user_lat = station_lat / math.pi  # 用户纬度
    #         user_lon = station_lon / math.pi  # 用户经度
    #         '''换算用户-卫星高度角 方位角/semi-circles'''
    #         E_semi = E / math.pi
    #         A_semi = A / math.pi
    #         '''用户位置与电离层交点的地球投影之间的地球中心夹角/semi-circles'''
    #         fai = 0.0137 / (E_semi + 0.11) - 0.022
    #         '''计算电离层穿刺点地理纬度、经度/semi-circles'''
    #         i_lat = user_lat + fai * math.cos(A)
    #         if abs(i_lat) <= 0.416:
    #             pass
    #         elif i_lat > 0.416:
    #             i_lat = 0.416
    #         else:
    #             i_lat = -0.416
    #         i_lon = user_lon + fai * math.sin(A) / math.cos(i_lat * math.pi)
    #         '''计算电离层穿刺点地磁纬度/semi-circles'''
    #         m_lat = i_lat + 0.064 * math.cos((i_lon - 1.617) * math.pi)
    #         '''计算倾斜因子F'''
    #         F = 1.0 + 16.0 * (0.53 - E_semi) * (0.53 - E_semi) * (0.53 - E_semi)
    #
    #         ut = (epoch % 86400) / 3600.
    #         TEC = compute_galileo_ionospheric(i_lat * 180, i_lon * 180, ut, ionospheric_corr, mth, f1)
    #         i_err = TEC * F
    #     return [F, m_lat, i_err, TEC, i_lat, i_lon, 0, 0]
    else:
        mf = 0
        m_lat = 0
        i_err = 0
        iz_t = 0
        ipp_lat = 0
        ipp_lon = 0
        return [mf, m_lat, i_err, iz_t, ipp_lat, ipp_lon]  # 倾斜因子 穿刺点地磁纬度 改正值 垂直改正 穿刺点地理纬度 穿刺点地理经度
    # if iono_flag == 0:  # K8
    #     if f1 == 1561.098e6:  # B1I
    #         '''为用户和穿刺点的地心张角，单位为弧度'''
    #         fai = math.pi / 2 - E - math.asin(R / (R + h) * math.cos(E))
    #         '''用户地理纬度、经度、高度'''
    #         [station_lat, station_lon, station_h] = ecef2llh(station_xyz)
    #         '''电离层穿刺点的地理纬度、经度/rad'''
    #         m_lat = math.asin(math.sin(station_lat) * math.cos(fai) + math.cos(station_lat) * math.sin(fai) * math.cos(A))
    #         m_lon = station_lon + math.asin(math.sin(fai) * math.sin(A) / math.cos(m_lat))
    #         ipp_lat = m_lat * 180 / math.pi
    #         ipp_lon = m_lon * 180 / math.pi
    #         '''a2为白天电离层延迟余弦曲线的幅度'''
    #         a2 = 0
    #         for i in range(4):
    #             if i == 0:
    #                 middle = ionospheric_corr[0][i]
    #             elif i == 1:
    #                 middle = ionospheric_corr[0][i] * (abs(m_lat / math.pi))
    #             elif i == 2:
    #                 middle = ionospheric_corr[0][i] * (abs(m_lat / math.pi)) * (abs(m_lat / math.pi))
    #             elif i == 3:
    #                 middle = ionospheric_corr[0][i] * (abs(m_lat / math.pi)) * (abs(m_lat / math.pi)) * (abs(m_lat / math.pi))
    #             a2 = a2 + middle
    #         if a2 >= 0:
    #             a2 = a2
    #         else:
    #             a2 = 0
    #         '''a4为余弦曲线的周期，单位为秒'''
    #         a4 = 0
    #         for i in range(4):
    #             a4 = a4 + ionospheric_corr[1][i] * (abs(m_lat / math.pi)) ** i
    #         if a4 >= 172800:
    #             a4 = 172800
    #         elif a4 < 72000:
    #             a4 = 72000
    #         else:
    #             a4 = a4
    #         '''sec in week'''
    #         te = epoch % (86400 * 7)
    #         t = (te + m_lon * 43200 / math.pi) % 86400  # t 是接收机至卫星连线与电离层交点（穿刺点 M）处的地方时/s
    #
    #         ''' B1I信号的电离层垂直延迟改正'''
    #         if abs(t - 50400) < (a4 / 4):
    #             iz_t = 5e-9 + a2 * math.cos(2 * math.pi * (t - 50400) / a4)
    #         else:
    #             iz_t = 5e-9
    #         ''' B1I 信号传播路径上的电离层延迟/s'''
    #         mf = 1 / (math.sqrt(1 - (R / (R + h) * math.cos(E)) ** 2))
    #         i_t = iz_t * mf
    #
    #         i_err = i_t * c
    #     else:  # B1C
    #         '''为用户和穿刺点的地心张角，单位为弧度'''
    #         fai = math.pi / 2 - E - math.asin(R / (R + h_ion) * math.cos(E))
    #         '''用户地理纬度、经度、高度'''
    #         [station_lat, station_lon, station_h] = ecef2llh(station_xyz)
    #         '''电离层穿刺点的地理纬度、经度/rad'''
    #         m_lat = math.asin(math.sin(station_lat) * math.cos(fai) + math.cos(station_lat) * math.sin(fai) * math.cos(A))
    #         m_lon = station_lon + math.asin(math.sin(fai) * math.sin(A) / math.cos(m_lat))
    #         ipp_lat = m_lat * 180 / math.pi
    #         ipp_lon = m_lon * 180 / math.pi
    #         '''判断此时时间'''
    #         [now_iono_bdsa, now_iono_bdsb] = read_iono(epoch, ionospheric_corr, f1, iono_flag)
    #         '''a2为白天电离层延迟余弦曲线的幅度'''
    #         a2 = 0
    #         for i in range(4):
    #             if i == 0:
    #                 middle = ionospheric_corr[0][i]
    #             elif i == 1:
    #                 middle = ionospheric_corr[0][i] * (abs(m_lat / math.pi))
    #             elif i == 2:
    #                 middle = ionospheric_corr[0][i] * (abs(m_lat / math.pi)) * (abs(m_lat / math.pi))
    #             elif i == 3:
    #                 middle = ionospheric_corr[0][i] * (abs(m_lat / math.pi)) * (abs(m_lat / math.pi)) * (
    #                     abs(m_lat / math.pi))
    #             a2 = a2 + middle
    #         if a2 >= 0:
    #             a2 = a2
    #         else:
    #             a2 = 0
    #         '''a4为余弦曲线的周期，单位为秒'''
    #         a4 = 0
    #         for i in range(4):
    #             a4 = a4 + now_iono_bdsb[i] * (abs(m_lat / math.pi)) ** i
    #         if a4 >= 172800:
    #             a4 = 172800
    #         elif a4 < 72000:
    #             a4 = 72000
    #         else:
    #             a4 = a4
    #         '''sec in week'''
    #         te = (epoch - 14) % (86400 * 7)
    #         t = (te + m_lon * 43200 / math.pi) % 86400  # t 是接收机至卫星连线与电离层交点（穿刺点 M）处的地方时/s
    #
    #         ''' B1C信号的电离层垂直延迟改正'''
    #         if abs(t - 50400) < (a4 / 4):
    #             iz_t = 5e-9 + a2 * math.cos(2 * math.pi * (t - 50400) / a4)
    #         else:
    #             iz_t = 5e-9
    #         ''' B1C 信号传播路径上的电离层延迟/s'''
    #         mf = 1 / (math.sqrt(1 - (R / (R + h_ion) * math.cos(E)) ** 2))
    #         i_t = iz_t * mf
    #
    #         i_err = i_t * c
    # else:
    #     if f1 == 1575.42e6:
    #         '''为用户和穿刺点的地心张角，单位为弧度'''
    #         fai = math.pi / 2 - E - math.asin(R / (R + h_ion) * math.cos(E))
    #         '''用户地理纬度、经度、高度'''
    #         [station_lat, station_lon, station_h] = ecef2llh(station_xyz)
    #         '''电离层穿刺点的地理纬度、经度/rad'''
    #         g_lat = math.asin(math.sin(station_lat) * math.cos(fai) + math.cos(station_lat) * math.sin(fai) * math.cos(A))
    #         g_lon = station_lon + math.atan((math.sin(fai) * math.sin(A) * math.cos(station_lat) / (math.cos(fai) - math.sin(station_lat) * math.sin(g_lat))))
    #         ipp_lat = g_lat * 180 / math.pi
    #         ipp_lon = g_lon * 180 / math.pi
    #         '''地固坐标系下电离层穿刺点的地磁纬度、经度/rad'''
    #         m_lat = math.asin(math.sin(M_lat) * math.sin(g_lat) + math.cos(M_lat) * math.cos(g_lat) * math.cos(g_lon - M_lon))
    #         sinlon1 = (math.cos(g_lat) * math.sin(g_lon - M_lon)) / math.cos(m_lat)
    #         coslon1 = -(math.sin(g_lat) - math.sin(M_lat) * math.sin(m_lat)) / (math.cos(M_lat) * math.cos(m_lat))
    #         m_lon = math.atan2(sinlon1, coslon1)
    #
    #         '''日固坐标系下电离层穿刺点的地磁纬度、经度/rad'''
    #         mjd_day = time_to_mjd(epoch)
    #         S_ion = math.pi * (1 - 2 * mjd_day)
    #         lat1 = m_lat
    #         lon1 = m_lon - math.atan2(math.sin(S_ion - M_lon), math.sin(M_lat) * math.cos(S_ion - M_lon))
    #
    #         '''计算Ai'''
    #         [p, p0, a] = cal_ai(lat1, lon1)
    #
    #         '''计算A0'''
    #         a0 = cal_a0(epoch, lat1, lon1, p)
    #
    #         '''计算中间过程'''
    #         ai = read_iono(epoch, ionospheric_corr, f1, iono_flag)
    #         vtec = 0
    #         for i in range(9):
    #             vtec = vtec + a[i] * ai[i]
    #
    #         vtec = vtec + a0
    #         '''计算Mf'''
    #         mf = 1 / (math.sqrt(1 - (R / (R + h_ion) * math.cos(E)) ** 2))
    #
    #         K = 40.28e16 / (f1 * f1)
    #         '''计算Tion'''
    #         i_err = mf * K * vtec
    #
    #         iz_t = K * vtec / c


if __name__ == '__main__':
    station_xyz = [float(-2327570.5381), float(5387307.5936), float(2489616.6739)]
    llh = ecef2llh(station_xyz)
    print(llh)




