'''
@Description: 绘制主应变箭头，
*******但不知为什么在这里没有调用，主函数draw_stressAndatrain.py中也有这一部分，后续绘制应变应力在做考虑
@Author: QiLan Gao
@Date: 2025-04-06 21:22:34
@LastEditTime: 2025-09-20 11:51:04
@LastEditors: QiLan Gao
'''
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrow

def save_mask(lon_, lat_, shear_strain_, output_path):
    # 保存裁剪后的数据到 CSV 文件
    cropped_data = np.column_stack((lon_, lat_, shear_strain_))
    output_cropped = output_path
    np.savetxt(output_cropped, cropped_data, delimiter=",", header="lon,lat,shear_strain", comments="")
    print(f"裁剪后的数据已保存到 {output_cropped}")

def red_fault_cubit(fault_path):
    
    fault_data_GS84_nosort , fault_data_math_nosort = [] , []
    with open(fault_path,"r") as f_data:
        f_datas = f_data.readlines()[1:]
        for line in f_datas:
            line_data=line.strip().split(",")
            # line_data_float = [float(line_data[1]),float(line_data[2]),round(float(line_data[3]),4)]
            line_data_float = [float(line_data[1]),float(line_data[2])]
            fault_data_math_nosort.append(line_data_float)
            # fault_data_GS84_nosort.append([(line_data_float[0]*111.1951-11031.6659)*1000,(line_data_float[1]*89.1357-2945.0435)*1000])
            fault_data_GS84_nosort.append([(line_data_float[0]/1000+11031.6659)/111.1951,(line_data_float[1]/1000+2945.0435)/89.1357])
    fault_data_math = sorted(fault_data_math_nosort, key=lambda x: x[0])
    fault_data_GS84 = sorted(fault_data_GS84_nosort, key=lambda x: x[0])
    # grid_x_flat_processed = (grid_x/1000 + 11031.6659) / 111.1951
    # grid_y_flat_processed = (grid_y/1000 + 2945.0435) / 89.1357
    # print(fault_data_math)
    return fault_data_math,fault_data_GS84

def read_fault_data(fault_file, lon_range=(101.5, 107.5), lat_range=(34, 39.5)):
    faults = []
    current_fault = None
    
    with open(fault_file, 'r') as f:
        # lines = f.readlines()
        # print("文件总行数：", len(lines))
        for line in f:
            line = line.strip()
            if not line:  # 跳过空行
                continue
                
            if line.startswith('>'):
                # 新断层开始
                if current_fault is not None:
                    faults.append(current_fault)
                
                # 更健壮的头部解析
                parts = line.split()
                if len(parts) >= 2:
                    fault_name = parts[1] if len(parts) > 1 else f"Fault_{len(faults)+1}"
                    fault_color = parts[2] if len(parts) > 2 else "black"
                else:
                    fault_name = f"Fault_{len(faults)+1}"
                    fault_color = "black"
                
                current_fault = {
                    'name': fault_name,
                    'color': fault_color,
                    'coords': []
                }
            elif current_fault is not None:
                # 添加坐标点
                try:
                    lon, lat = map(float, line.split())
                    current_fault['coords'].append((lon, lat))
                except ValueError:
                    print(f"警告: 跳过无法解析的行: {line}")
    
    # 添加最后一个断层
    if current_fault is not None and current_fault['coords']:
        faults.append(current_fault)
    
    # 筛选在研究区内的断层
    filtered_faults = []
    for fault in faults:
        coords = np.array(fault['coords'])
        
        # 检查是否有任何点在研究区内
        in_region = ((coords[:, 0] >= lon_range[0]) & (coords[:, 0] <= lon_range[1]) &
                    (coords[:, 1] >= lat_range[0]) & (coords[:, 1] <= lat_range[1]))
        if np.any(in_region):
            # 裁剪到研究区范围内
            filtered_coords = coords[in_region]
            fault['coords'] = filtered_coords.tolist()
            filtered_faults.append(fault)
    
    return filtered_faults

# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 修正后的主应变箭头绘制部分
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
'''
@description: 计算最大剪切应变
@Author: QiLan Gao
@Date: 2025-04-11 16:23:53
@return {*}
@param {*} exx
@param {*} exy
@param {*} eyy
'''
def calculate_principal_strains(exx, exy, eyy):
    # 计算最大剪切应变
    emax = np.sqrt((exx-eyy)**2/4 + exy**2)
    
    # 主应变大小 (单位: nanostrain/yr)
    e1 = (exx + eyy)/2 + emax  # 最大主应变
    e2 = (exx + eyy)/2 - emax  # 最小主应变
    
    # 计算方位角(度) - 最大主应变方向
    azimuth = np.rad2deg(0.5 * np.arctan2(2*exy, (exx-eyy)))
    
    return e1, e2, azimuth

'''
@description: 绘制主应变图例
@Author: QiLan Gao
@Date: 2025-04-11 16:24:07
@return {*}
@param {*} ax 图
@param {*} legend_data 图例数据
@param {*} magnification  缩放系数
'''
def lenge_plot_tensor_arrows_(ax, legend_data, magnification,color='white'):
    quivers = plot_tensor_arrows_(ax=ax,lon=np.array([legend_data[0]]), lat=np.array([legend_data[1]]), e1=np.array([legend_data[2]]),
                        e2=np.array([legend_data[3]]), azimuth=np.array([legend_data[4]]),magnification=magnification,clip_on=False,color=color
                        )
    return quivers

def plot_tensor_arrows_(ax, lon, lat, e1, e2, azimuth, scale_factor=1,magnification=None,clip_on=True,color='white'):
    # 数据准备
    # mask = ~np.isnan(e1) & ~np.isnan(azimuth)
    # lon, lat, e1, e2, azimuth = lon[mask], lat[mask], e1[mask], e2[mask], azimuth[mask]
    print(f"e1(最大主应变)最大拉伸方向 的最小值: {np.nanmin(e1)}, 最大值: {np.nanmax(e1)}\ne2(最小主应变)垂直方向 的最小值: {np.nanmin(e2)}, 最大值: {np.nanmax(e2)}")

    # # 动态缩放
    if magnification is None:
        max_strain = max(np.nanmax(np.abs(e1)), np.nanmax(np.abs(e2)))    
        magnification = (0.05 * (ax.get_xlim()[1] - ax.get_xlim()[0])) / max_strain * scale_factor+0.000
    else:   
        pass
    # magnification = 0.1
    print(f"动态缩放系数: {magnification}")
    # 106.5 37.5
    # lon = np.append(lon, 106.9)
    # lat = np.append(lat, 39.2)
    # e1 = np.append(e1, 10)
    # e2 = np.append(e2, -10)
    # azimuth = np.append(azimuth, 45)
    # 四向角度计算（保持原始旋转）
    angles = np.array([azimuth, azimuth+90, azimuth+180, azimuth+270]) % 360
    # angles = angles*-1
    # 
    strains = np.array([e1, e2, e1, e2])
    # colors = ['r', 'r', 'r', 'r']
    # colors = ['white', 'white', 'white', 'white']
    colors = ['white', 'white', 'white', 'white']
    #slateblue deeppink
    colors = color
    # 绘制箭头（关键修复点）
    quivers = []
    width_=0.003
    headwidth_=4.0
    headlength_=6.0
    headaxislength_=5.8
    for i in range(0,4,2):
        print(i)
        u = strains[i] * magnification * np.cos(np.radians(angles[i]))
        v = strains[i] * magnification * np.sin(np.radians(angles[i]))
        q1 = ax.quiver(
            lon, lat, u, v,
            angles='xy',      
            scale_units='xy',   
            scale=scale_factor,          
            pivot='tail',     
            width=width_,  
            headwidth=headwidth_, 
            headlength=headlength_, 
            headaxislength=headaxislength_,   
            color=colors,
            clip_on=clip_on,
            zorder=5
        )
        quivers.append(q1)
        u2 = strains[i+1] * magnification * np.cos(np.radians(angles[i+1]))
        v2 = strains[i+1] * magnification * np.sin(np.radians(angles[i+1]))
        q2 = ax.quiver(
            lon, lat, u2, v2,
            angles='xy',      
            scale_units='xy',   
            scale=scale_factor,          
            pivot='tip',     
            width=width_,  
            headwidth=headwidth_, 
            headlength=headlength_, 
            headaxislength=headaxislength_,    
            color=colors,
            clip_on=clip_on,
            zorder=5
        )
        quivers.append(q2)
    # 验证第一个点的箭头方向
    sample_idx = 0
    print(f"方向验证 - 理论角度: {angles[0][sample_idx]:.1f}° -> "
          f"实际向量: [u={u[sample_idx]:.2e}, v={v[sample_idx]:.2e}]\n\n")
    return quivers,magnification

def plot_tensor_arrows(ax, lon, lat, e1, e2, azimuth, scale_factor=1):
    """
    使用 FancyArrow 绘制主应变箭头
    """
    # 数据准备
    print(f"e1(最大主应变)最大拉伸方向 的最小值: {np.nanmin(e1)}, 最大值: {np.nanmax(e1)}")
    print(f"e2(最小主应变)垂直方向 的最小值: {np.nanmin(e2)}, 最大值: {np.nanmax(e2)}")

    # 动态缩放
    max_strain = max(np.nanmax(np.abs(e1)), np.nanmax(np.abs(e2)))
    magnification = (0.05 * (ax.get_xlim()[1] - ax.get_xlim()[0])) / max_strain * scale_factor 
    lon = np.append(lon, 107.2)
    lat = np.append(lat, 34.2)
    e1 = np.append(e1, 400)
    e2 = np.append(e2, -400)
    azimuth = np.append(azimuth, 45)
    # 四向角度计算（保持原始旋转）
    angles = np.radians(np.array([azimuth, azimuth + 90, azimuth + 180, azimuth + 270]) % 360)
    strains = np.array([e1, e2, e1, e2])
    colors = ['blue', 'red', 'blue', 'red']  # 自定义箭头颜色
    colors = "white"
    # 绘制箭头
    for i in range(0, 4, 2):
        u = strains[i] * magnification * np.cos(angles[i])
        v = strains[i] * magnification * np.sin(angles[i])
        width_=0.004
        headwidth_=0.1
        headlength_=0.1
        for x, y, dx, dy in zip(lon, lat, u, v):
            # 计算箭头长度
            arrow_length = np.sqrt(dx**2 + dy**2)

            # 绘制箭头
            arrow = FancyArrow(
                x, y, dx, dy,  # 起点 (x, y) 和方向 (dx, dy)
                width=width_ * arrow_length,  # 箭头杆的宽度
                head_width=headwidth_ * arrow_length,  # 箭头头部的宽度
                head_length=headlength_ * arrow_length,  # 箭头头部的长度
                color=colors,  # 箭头填充颜色
                edgecolor='black',  # 箭头边框颜色
                linewidth=0.5,  # 边框宽度
                zorder=5
            )
            ax.add_patch(arrow)
        u = strains[i+1] * magnification * np.cos(angles[i+1])
        v = strains[i+1] * magnification * np.sin(angles[i+1])
        for x, y, dx, dy in zip(lon, lat, u, v):
            # 计算箭头长度
            arrow_length = np.sqrt(dx**2 + dy**2)
            x_start = x - dx / arrow_length * headlength_ * arrow_length
            y_start = y - dy / arrow_length * headlength_ * arrow_length
            # 绘制箭头
            arrow = FancyArrow(
                x_start, y_start, dx, dy,  # 起点 (x, y) 和方向 (dx, dy)
                width=width_ * arrow_length,  # 箭头杆的宽度
                head_width=headwidth_ * arrow_length,  # 箭头头部的宽度
                head_length=headlength_ * arrow_length,  # 箭头头部的长度
                color=colors,  # 箭头填充颜色
                edgecolor='black',  # 箭头边框颜色
                linewidth=0.5,
                zorder=5  # 边框宽度
            )
            ax.add_patch(arrow)

    # 验证第一个点的箭头方向
    sample_idx = 10
    print(f"方向验证 - 理论角度: {np.degrees(angles[0][sample_idx]):.1f}° -> "
          f"实际向量: [u={u[sample_idx]:.2e}, v={v[sample_idx]:.2e}]")


# def plot_strain_ellipses(ax, lon, lat, e1, e2, azimuth, scale=1e8):
#     """用椭圆表示应变张量"""
#     for x, y, s1, s2, ang in zip(lon, lat, e1, e2, azimuth):
#         # 椭圆参数（长轴=e1，短轴=e2）
#         ellipse = Ellipse((x, y), 
#                          width=abs(s1)*scale, 
#                          height=abs(s2)*scale,
#                          angle=ang,
#                          facecolor='none',
#                          edgecolor='purple' if s1>0 else 'green',
#                          linewidth=1.2,
#                          alpha=0.7)
#         ax.add_patch(ellipse)
        
#         # 标记主方向
#         ax.plot([x, x + s1*scale*np.cos(np.radians(ang))],
#                [y, y + s1*scale*np.sin(np.radians(ang))],
#                'r-', lw=1)
#         ax.plot([x, x + s2*scale*np.cos(np.radians(ang+90))],
#                [y, y + s2*scale*np.sin(np.radians(ang+90))],
#                'b-', lw=1)
def get_Column_dict(file_path):
    df = pd.read_csv(file_path, delim_whitespace=True, nrows=0)
    column_dict = {col: idx for idx, col in enumerate(df.columns)}
    return column_dict