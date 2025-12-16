import numpy as np
import re
from func_time_convert import gpst2time, time2epoch
from func_tools import UTC2SEC, llh2ecef
import matplotlib.pyplot as plt

# 设置font字典为 SimSun（宋体），大小为12（默认为10）
font = {'family': 'SimHei',
        'size': '15'}
# 设置 字体
plt.rc('font', **font)
# 解决中文字体下坐标轴负数的负号显示问题
plt.rc('axes', unicode_minus=False)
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
        self.tobs = 0
        self.tstart = 0
        self.tend = 0
        self.runtime = 0

def read_rtpos(RT_relpath):
    index = 0
    user_rtpos = [rt_pos() for _ in range(172800)]
    with open(RT_relpath, 'r') as file:
        line = file.readline()
        while line:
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
                user_rtpos[index].route = int(parts[8]) # 0=NPA；1=APV-I；2=LPV-200
                user_rtpos[index].freq = parts[9][0]
                user_rtpos[index].alg = parts[9][1]
                numbers = re.findall(r'\d+', parts[10])
                user_rtpos[index].satnum = [int(numbers[i]) for i in range(3)]
                user_rtpos[index].HPL = float(parts[11])
                user_rtpos[index].VPL = float(parts[13])
                user_rtpos[index].status = parts[15]
                user_rtpos[index].PDOP = float(parts[16])
                user_rtpos[index].HDOP = float(parts[17])
                user_rtpos[index].VDOP = float(parts[18])
                # 读取timetag
                current_position = file.tell()  # 记录当前文件指针位置
                #line = file.readline()  # 读取一行
                line = file.readline()  # 读取一行
                parts = re.split(r'\s+', line)  # 按空格将字符串分割成多个部分
                if parts[0] == "tobs:":
                    user_rtpos[index].tobs = float(parts[1])
                    user_rtpos[index].tstart = float(parts[3])
                    user_rtpos[index].tend = float(parts[5])
                else:
                    # 需要退回时
                    file.seek(current_position)  # 返回到之前记录的位置
                index += 1
            else:
                pass
            line = file.readline()
        return user_rtpos[0:index], index

def extract_values(input_string):
    # 定义要提取的字段关键字
    keys = ["obs time", "start time", "end time"]
    # 初始化一个字典来存储提取的值
    extracted_values = {}

    # 遍历关键字，提取对应的值
    for key in keys:
        # 构造完整的键（包含冒号）
        full_key = f"{key}:"
        # 查找关键字在字符串中的位置
        start_pos = input_string.find(full_key)
        if start_pos != -1:
            # 定位到数值的起始位置
            start_pos += len(full_key)
            # 查找数值后的空格或字符串结束位置
            end_pos = input_string.find(" ", start_pos)
            if end_pos == -1:  # 如果没有找到空格，说明数值是字符串的最后部分
                end_pos = len(input_string)
            # 提取数值并转换为浮点数
            value = float(input_string[start_pos:end_pos])
            extracted_values[key] = value

    return extracted_values

if __name__ == '__main__':
    '运行参数设置'
    # root_rt_timetag = r"D:\zly\deskdop\RT_Data\rover\20250415\rtpos.gga" # 青岛
    # root_rt_timetag = r"D:\zly\deskdop\RT_Data\rover\20250423\rtpos.gga"  # 沈阳
    root_rt_timetag = r"D:\zly\deskdop\项目进展\可视化导航项目\试飞报告\通航试飞数据\二进制原始数据\移动站实时运行结果.gga"
    # root_rt_timetag = r"D:\zly\deskdop\RT_Data\rover\20250610\rtpos.gga"
    user_rtpos, epoch_num = read_rtpos(root_rt_timetag)
    # root_rt_timetag1 = r"D:\zly\deskdop\RT_Data\base\araim\rtpos2025059.gga"
    # root_rt_timetag2 = r"D:\zly\deskdop\RT_Data\base\araim\rtpos2025060.gga"
    # root_rt_timetag3 = r"D:\zly\deskdop\RT_Data\base\araim\rtpos2025061.gga"
    # station_flag = 0  # 1:使用已知位置真值 0:用定位均值作为真值
    # user_rtpos1, epoch_num1 = read_rtpos(root_rt_timetag1)
    # user_rtpos2, epoch_num2 = read_rtpos(root_rt_timetag2)
    # user_rtpos3, epoch_num3 = read_rtpos(root_rt_timetag3)
    #
    # epoch_num = epoch_num1 + epoch_num2 + epoch_num3
    # user_rtpos = user_rtpos1 + user_rtpos2 + user_rtpos3

    alg_check = ["S", "R", "D", "A", "P", "N", "ALL"]
    time_start = [[] for _ in range(7)]  # 0: SF SBAS 1: RAIM 2: DF SBAS 3:ARAIM 4: SPP 5: Notpos 6: all
    time_end = [[] for _ in range(7)]
    time_obs = [[] for _ in range(7)]
    time_run = [[] for _ in range(7)]
    time_num = 0
    pos = [[] for _ in range(3)]
    cnt = 0
    time_check = user_rtpos[0].UTC
    time_lose = []
    # time_limit = []
    time_limit = range(10918, 14309)
    for i in range(epoch_num):
        if time_limit != [] and user_rtpos[i].UTC not in time_limit:
            continue

        if user_rtpos[i].status != "V":
            while (user_rtpos[i].tobs + cnt * 86400) > time_check:
                time_lose.append(time_check)
                time_check += 1
            time_start[6].append(user_rtpos[i].tstart + cnt * 86400)
            time_end[6].append(user_rtpos[i].tend + cnt * 86400)
            time_obs[6].append(user_rtpos[i].tobs + cnt * 86400)
            pos[0].append(user_rtpos[i].xyz[0])
            pos[1].append(user_rtpos[i].xyz[1])
            pos[2].append(user_rtpos[i].xyz[2])
            time_run[6].append(user_rtpos[i].tend - user_rtpos[i].tstart)
            for j in range(6):
                if user_rtpos[i].alg == alg_check[j]:
                    time_start[j].append(user_rtpos[i].tstart + cnt * 86400)
                    time_end[j].append(user_rtpos[i].tend + cnt * 86400)
                    time_obs[j].append(user_rtpos[i].tobs + cnt * 86400)
                    time_run[j].append(user_rtpos[i].tend - user_rtpos[i].tstart)
            if abs(user_rtpos[i].tobs - 86400) < 0.1:
                cnt += 1
            time_check += 1


    for i in range(7):
        if time_run[i] != []:
            avg_time = np.mean(time_run[i])
            max_time = max(time_run[i])
            print(alg_check[i], "历元数目:", len(time_run[i]))
            print(alg_check[i], "平均运行时间:", avg_time)
            print(alg_check[i], "最长运行时间:", max_time)

            plt.figure(1, figsize=(10, 6))
            ax = plt.gca()  # 获取边框
            ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
            ax.spines['left'].set_linewidth(2)
            ax.spines['top'].set_linewidth(2)
            ax.spines['right'].set_linewidth(2)

            plt.scatter(time_obs[i], time_run[i], label='运行时间', zorder=2, alpha=1, s=7)
            plt.axhline(y=0.7, color='r', label='程序运行耗时上限')
            plt.ylim([-0.01, 1.1])
            plt.xlim([time_obs[i][0], time_obs[i][-1]])
            plt.title("程序运行耗时")
            plt.xlabel("历元/s")
            plt.ylabel("耗时/s")
            plt.tight_layout()
            plt.show()

    print("x均值", np.mean(pos[0]))
    print("y均值", np.mean(pos[1]))
    print("z均值", np.mean(pos[2]))
    pass