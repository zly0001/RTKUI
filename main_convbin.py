import subprocess
# exe路径
Convbin_exe_Path = r'D:\zly\deskdop\RTKUI\convbin\convbin.exe'
# Convbin_exe_Path = r'D:\zly\deskdop\RTKUI\convbin.exe'
# fileconvbin = r'G\202312\SSR20231201000000.dat'
# for i in range(1,30):
# 待解码文件路径
fileconvbin = r'D:\zly\deskdop\RT_Data\base\20250718-第一次试飞\虚拟站\test_PC_20250718000131.dat'
# command = [Convbin_exe_Path, '-r', 'hemis', '-v', '3.04', fileconvbin]
command = [Convbin_exe_Path, '-r', 'rtcm3', '-v', '3.04', fileconvbin]
process = subprocess.run(command, creationflags=subprocess.CREATE_NEW_CONSOLE)