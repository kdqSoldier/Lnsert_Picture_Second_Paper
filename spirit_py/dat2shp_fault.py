'''
@Description: 将断层的DAT文件转换为Shapefile格式，便于在GIS软件中使用
@Author: QiLan Gao
@Date: 2025-06-27 10:11:20
@LastEditTime: 2025-06-27 10:11:24
@LastEditors: QiLan Gao
'''  
# 安装方式：pip install pyshp
import shapefile
from pyproj import CRS

# 输入路径：你的 .dat 文件
dat_path = "fault_all_china.dat"

# 输出路径：Shapefile（生成4个文件：.shp/.shx/.dbf/.prj）
shp_path = "fault/fault_lines.shp"

# Step 1: 读取和解析 .dat 文件
faults = []
current_fault = None

with open(dat_path, "r") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        if line.startswith(">"):  # 新断层开始
            if current_fault:
                faults.append(current_fault)
            parts = line.split()
            fault_name = parts[1] if len(parts) > 1 else "Unnamed"
            current_fault = {"name": fault_name, "points": []}
        else:
            try:
                lon, lat = map(float, line.split())
                current_fault["points"].append((lon, lat))
            except ValueError:
                continue

# 添加最后一个断层
if current_fault:
    faults.append(current_fault)

# Step 2: 创建 Shapefile（Polyline）
with shapefile.Writer(shp_path, shapeType=shapefile.POLYLINE) as w:
    w.field("fault_name", "C")  # 添加属性字段

    for fault in faults:
        if len(fault["points"]) >= 2:  # 至少两个点才能构成线
            w.line([fault["points"]])
            w.record(fault["name"])

# Step 3: 写入投影信息（WGS84）
with open(shp_path.replace(".shp", ".prj"), "w") as f:
    f.write(CRS.from_epsg(4326).to_wkt())  # EPSG:4326 = WGS84

print("Shapefile 写入完成：", shp_path)
