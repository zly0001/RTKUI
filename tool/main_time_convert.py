from func_time_convert import time2epoch

# 应用程序入口
if __name__ == "__main__":
    mode = 1
    if mode == 1:  # utc转时分秒
        utc = 27099
        hour = utc // 3600
        min = (utc - hour * 3600) // 60
        sec = utc - hour * 3600 - min * 60
        print(hour, " ", min, " ", sec)

    elif mode == 3:
        unixtime = 1741079544
        epoch_time = time2epoch(unixtime)
        UTC = epoch_time[3] * 3600 + epoch_time[4] * 60 + epoch_time[5]
        print("UTC时间是", UTC)