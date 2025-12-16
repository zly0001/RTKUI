from func_tools import ecef2llh, llh2ecef, ecef2enu
from func_time_convert import time2epoch, epoch2time
import math

#
def cal_distance(pos1_xyz, pos2_xyz):
    d = 0
    for i in range(3):
        d += (pos1_xyz[i] - pos2_xyz[i]) ** 2
    d = math.sqrt(d)
    return d


if __name__ == '__main__':
    mod = 0
    '''UTC天内秒转时分秒'''
    if mod == 0:
        time = 10905
        hour = time // 3600
        tmp = time - hour * 3600
        min = tmp // 60
        tmp = tmp - min * 60
        sec = tmp
        print(hour, min, sec)
    '''经纬高转ECEF'''
    if mod == 1:
        #llh = [36.16751533, 120.22928315, 0.045]
        llh = [0, 0, 0]
        lat = [34, 49.4674189, 0]
        lon = [109, 32.3946081, 0]
        h = 346.457
        llh[0] = lat[0] + lat[1] / 60 + lat[2] / 3600
        llh[1] = lon[0] + lon[1] / 60 + lon[2] / 3600
        llh[2] = h
        pos = llh2ecef(llh)
        print(pos)
    '''ECEF转经纬高'''
    if mod == 2:
        pos1 = []
        # pos1 = [-2195022.2175, 4389741.4363, 4059881.9394] # 北京
        # pos1 = [-2587703.7524, 4455911.0816, 3746306.5475]  # 青岛
        # pos1 = [-2601481.7703,  3951803.1548,  4263161.5806] # 沈阳
        pos1 = [-2595530.4841, 3939976.9650, 4277654.3718]  # 蒲城基准站rtk结果
        llh = ecef2llh(pos1)
        llh[0] = llh[0] / 3.1415926 * 180
        llh[1] = llh[1] / 3.1415926 * 180
        # print(llh)
        lat = []
        lon = []
        for i in range(1):
            tmp = int(llh[0])
            lat.append(tmp)
            llh[0] = (llh[0] - tmp) * 60
        lat.append(llh[0])
        for i in range(1):
            tmp = int(llh[1])
            lon.append(tmp)
            llh[1] = (llh[1] - tmp) * 60
        lon.append(llh[1])
        print(lat, lon, llh[2])
    '''计算东北天定位误差'''
    if mod == 3:
        base = [-1753209.6070, 4939972.4586, 3622095.2826]
        rover = [-1753209.2306227826, 4939971.822230071, 3622095.0452151736]
        enu = ecef2enu(base, rover)
        print(enu)
    '''unixtime转UTC'''
    if mod == 4:
        unixtime = 1741079544
        epoch_time = time2epoch(unixtime)
        UTC = epoch_time[3] * 3600 + epoch_time[4] * 60 + epoch_time[5]
        print(unixtime, "对应的UTC时间是：", UTC)
    if mod == 5:
        epoch = [2025, 7, 17, 1, 48, 20]
        time = epoch2time(epoch)
        print(time)

