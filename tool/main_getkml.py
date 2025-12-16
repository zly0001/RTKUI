import simplekml
from func_tools import read_rtpos, rt_pos
import os
def generate_flight_kml(user_rtpos, output_path, name, time_limit):
    kml = simplekml.Kml(name=name, open=1)

    # 1.创建轨迹线
    coords = []
    for item in user_rtpos:
        if item.llh[0] != 0 and (time_limit == [] or item.UTC in time_limit):
            coords.append((item.llh[1], item.llh[0], item.llh[2]))

    # 创建轨迹线并设置样式
    linestring = kml.newlinestring(
        name="飞行路径",
        description=f"总点数: {len(coords)}",
        coords=coords
    )
    linestring.style.linestyle.color = simplekml.Color.red  # 红色轨迹
    linestring.style.linestyle.width = 3  # 线宽

    # 2. 添加起飞点和降落点
    if len(coords) >= 2:
        # 起飞点（第一个有效点）
        takeoff = kml.newpoint(
            name="起飞点",
            coords=[coords[0]]
        )
        takeoff.style.iconstyle.icon.href = "http://maps.google.com/mapfiles/kml/paddle/grn-blank.png"

        # 降落点（最后一个有效点）
        landing = kml.newpoint(
            name="降落点",
            coords=[coords[-1]]
        )
        landing.style.iconstyle.icon.href = "http://maps.google.com/mapfiles/kml/paddle/red-blank.png"

    # # 3. 添加关键航点（例如每100个点标记一个）
    # for i in range(0, len(coords), 100):
    #     if i > 0:  # 跳过起飞点
    #         wp = kml.newpoint(
    #             name=f"航点{i}",
    #             coords=[coords[i]]
    #         )
    #         wp.style.iconstyle.icon.href = "http://maps.google.com/mapfiles/kml/paddle/wht-blank.png"
    #         wp.style.iconstyle.scale = 0.7  # 缩小图标

    # 4. 添加飞行信息文件夹
    folder = kml.newfolder(name="飞行信息")
    folder.newpoint(
        name="飞行统计",
        coords=[coords[0]] if coords else [(0, 0, 0)],
        description=f"总历元数: {len(user_rtpos)}\n有效点数: {len(coords)}"
    )

    # 5. 保存KML文件
    kml.save(output_path)
    print(f"KML文件已生成: {output_path}")
    return len(coords)

if __name__ == '__main__':
    # 参数配置
    rtpos_root = r'D:\zly\deskdop\项目进展\可视化导航项目\试飞报告\通航试飞数据\二进制原始数据\移动站实时运行结果.gga'
    output_dir = r'D:\zly\deskdop\项目进展\可视化导航项目\试飞报告\通航试飞数据\二进制原始数据'
    name = "2025年11月6日下午飞行轨迹"
    # time_limit = []
    time_limit = range(24900, 27099)
    user_rtpos, epoch_rt = read_rtpos(rtpos_root)
    print(f"总历元数目: {epoch_rt}")

    # 生成KML文件
    kml_path = os.path.join(output_dir, "flight2.kml")
    valid_points = generate_flight_kml(user_rtpos, kml_path, name, time_limit)

    # 生成KMZ压缩文件（可选）
    # kml.savekmz(os.path.join(output_dir, "flight_trajectory.kmz"))

    print(f"处理完成！有效航点: {valid_points}/{epoch_rt}")