from pylab import *
from func_tools import ecef2enu, ecef2llh, read_rtpos
from func_time_convert import gpst2time, time2epoch
from tool.main_readrtkpos import plot_enu_pos, plot_cep

s = 1
linewidth = 1.5
labelsize = 20

class rtk_pos():
    def __init__(self):
        self.gpstweek = None
        self.gpstsec = None
        self.UTC = None
        self.llh = np.zeros(3)
        self.xyz = np.zeros(3)
        self.Q = None
        self.roll = None
        self.pitch = None
        self.head = None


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

                user_rtkpos[index].Q = 0

                index += 1
    return user_rtkpos[0:index], index

def UTC2hms(UTC):
    hour = UTC // 3600
    min = (UTC - hour * 3600) // 60
    sec = UTC - hour * 3600 - min * 60
    return hour, min, sec

def outsfzx(UTC, lat, lon, H, f):
    hour, min, sec = UTC2hms(UTC)
    hour = hour + 8
    lat_1 = int(lat)
    lat_2 = int((lat - lat_1) * 60)
    lat_3 = (lat - lat_1 - lat_2 / 60) * 3600
    lon_1 = int(lon)
    lon_2 = int((lon - lon_1) * 60)
    lon_3 = (lon - lon_1 - lon_2 / 60) * 3600
    line = f"{hour:02d}:{min:02d}:{sec:02d}.00   {lat_1} {lat_2} {lat_3:.5f}  {lon_1} {lon_2} {lon_3:.5f}      {H:.3f}\n"
    print(line, end="")
    f.write(line)

if __name__ == '__main__':
    '运行参数设置'
    root_user = r'D:\zly\deskdop\项目进展\可视化导航项目\试飞报告\试飞数据\第三次试飞数据\多级完好性监测样机运行结果_20250723.txt'
    user_userpos, user_num = read_rtpos(root_user)

    ins_flag = 1  # 1:读取姿态信息 0：不读取 此时ins结果应作为用户站

    rover_pos = user_userpos
    rover_num = user_num

    outfile = r'D:\zly\deskdop\试飞中心\PBHU转换结果\第三次试飞_20250723.txt'
    # with open(outfile, "w", encoding="utf-8") as f:
    f = open(outfile, "w", encoding="utf-8")
    f.write("ProcessInfo: 20250722\n")
    f.write("UTC Offset:  18 s\n")
    f.write("Local time:  +8.0 h, (UTC+08:00) China Daylight Time\n\n")
    f.write("  LocalTime         Latitude        Longitude        H-Ell     VEast    VNorth       VUp\n")
    f.write("      (HMS)       (+/-D M S)       (+/-D M S)          (m)     (m/s)     (m/s)     (m/s)\n")
    for i in range(rover_num):
        [lat, lon, h] = user_userpos[i].llh
        UTC = user_userpos[i].UTC
        if lat != 0:
            outsfzx(UTC, lat, lon, h, f)
    f.close()