import math
from datetime import datetime, timedelta

leaps = [
    [2017, 1, 1, 0, 0, 0, -18],
    [2015, 7, 1, 0, 0, 0, -17],
    [2012, 7, 1, 0, 0, 0, -16],
    [2009, 1, 1, 0, 0, 0, -15],
    [2006, 1, 1, 0, 0, 0, -14],
    [1999, 1, 1, 0, 0, 0, -13],
    [1997, 7, 1, 0, 0, 0, -12],
    [1996, 1, 1, 0, 0, 0, -11],
    [1994, 7, 1, 0, 0, 0, -10],
    [1993, 7, 1, 0, 0, 0, -9],
    [1992, 7, 1, 0, 0, 0, -8],
    [1991, 1, 1, 0, 0, 0, -7],
    [1990, 1, 1, 0, 0, 0, -6],
    [1988, 1, 1, 0, 0, 0, -5],
    [1985, 7, 1, 0, 0, 0, -4],
    [1983, 7, 1, 0, 0, 0, -3],
    [1982, 7, 1, 0, 0, 0, -2],
    [1981, 7, 1, 0, 0, 0, -1],
    [0]
]

gpst0 = [1980, 1, 6, 0, 0, 0]
gst0 = [1999, 8, 22, 0, 0, 0]
bdt0 = [2006, 1, 1, 0, 0, 0]



def time2epoch(t):
    mday = [
        31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31,  # 1970
        31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31,
        31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31,
        31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31
    ]

    days = int(t // 86400)
    sec = int(t - days * 86400)
    day = days % 1461
    for mon in range(48):
        if day >= mday[mon]:
            day -= mday[mon]
        else:
            break

    epoch_year = 1970 + days // 1461 * 4 + mon // 12
    epoch_month = mon % 12 + 1
    epoch_day = day + 1
    epoch_hour = sec // 3600
    epoch_minute = (sec % 3600) // 60
    epoch_second = (sec % 60)

    return [epoch_year, epoch_month, epoch_day, epoch_hour, epoch_minute, epoch_second]


def epoch2time(ep):
    # 'time is UNIX Time Stamp'
    # 'UNIX starts at 1970.1.1 00:00:00 UTC, including leap seconds'
    doy = [1, 31, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335]
    year, mon, day = int(ep[0]), int(ep[1]), int(ep[2])
    time = 0
    if year < 1970 or year > 2099 or mon < 1 or mon > 12:
        return time
    days = (year - 1970) * 365 + (year - 1969) // 4 + doy[mon - 1] + day - 2 + (1 if year % 4 == 0 and mon >= 3 else 0)
    time = days * 86400 + int(ep[3]) * 3600 + int(ep[4]) * 60 + ep[5]
    return time


def time2gpst(t):
    t0 = epoch2time(gpst0)
    sec = t - t0
    week = sec // (86400 * 7)
    tow = sec - week * 86400 * 7
    return tow, week


def gpst2time(week, sec):
    '考虑跳秒'
    t = epoch2time(gpst0)

    if sec < -1E9 or 1E9 < sec:
        sec = 0.0
    t += 86400 * 7 * week + sec - 18
    # i = 0
    # while leaps[i][0] > 0:
    #     if timediff(t, epoch2time(leaps[i])) >= 0.0:
    #         return timeadd(t, leaps[i][6])
    return t



def utc2gpst(t):
    i = 0
    while leaps[i][0] > 0:
        if timediff(t, epoch2time(leaps[i])) >= 0.0:
            return timeadd(t, -leaps[i][6])
    return t


def gpst2utc(t):
    i = 0
    while leaps[i][0] > 0:
        if timediff(t, epoch2time(leaps[i])) >= 0.0:
            return timeadd(t, leaps[i][6])
    return t


def timediff(t1, t2):
    return t1 - t2


def timeadd(t, sec):
    return t + sec
