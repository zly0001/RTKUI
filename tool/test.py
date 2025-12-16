import matplotlib.pyplot as plt
import numpy as np
from func_time_convert import *
import time
from datetime import datetime, timedelta


def timestamp_from_datetime(gpst):
    # UNIX 纪元 (1970年1月1日)
    unix_epoch = datetime(1970, 1, 1)
    gpst0_epoch =  datetime(1980, 1, 6)
    # 计算给定时间和 UNIX 纪元之间的时间差
    time_difference = unix_epoch - gpst0_epoch

    # 将时间差转换为秒数
    return gpst - time_difference.total_seconds()

def get_gpst():
    # GPS时间基准：1980年1月6日
    gps_epoch = datetime(1980, 1, 6)

    # 当前时间
    now = datetime.utcnow()

    # 计算GPS时间
    gps_time = now - gps_epoch
    gps_seconds = int(gps_time.total_seconds())

    return gps_seconds + 18


# 获取当前GPS时间
current_gpst = 43377
print(f"当前GPS时间: {current_gpst}秒")

tmp = gpst2time(current_gpst // (86400 * 7), current_gpst % (86400 * 7))
print(tmp)

unix_timestamp = timestamp_from_datetime(current_gpst)
print(unix_timestamp)

unix_time = int(time.time())
print(f"当前的UNIX时间戳: {unix_time}")

epoch = time2epoch(unix_time)
print(f"UNIX转epoch: {epoch}")

# 获取当前的UTC时间
utc_time = datetime.utcnow()
print(f"当前的UTC时间: {utc_time}")
