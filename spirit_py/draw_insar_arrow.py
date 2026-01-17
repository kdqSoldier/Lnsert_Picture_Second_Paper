'''
@Description: 绘制InSAR速度场，使用插值后的数据。箭头图形式。数据可通过get_allinast_data.py获取
@Author: QiLan Gao
@Date: 2025-06-17 11:31:24
@LastEditTime: 2025-09-20 11:36:21
@LastEditors: QiLan Gao
'''
# -*- coding: utf-8 -*-
import numpy as np
import pygmt
import pandas as pd
import os
import read_file
from scipy.interpolate import griddata
os.environ["GMT_VERBOSE"] = "d"

def read_data(file_path):
    """
    读取数据文件，返回 DataFrame
    """
    df = pd.read_csv(file_path, sep=r"\s+")
    return df

'''
@description: 在主图中添加 inset 图，子图
@Author: QiLan Gao
@Date: 2025-09-20 11:35:32
@return {*}
@param {*} fig
@param {*} region1: 主图区域
@param {*} region2: 研究区域
'''
def draw_inset(fig, region1, region2):

    with fig.inset(
        position="jTR+w7.00c/4.0c+o-0.24c/0.015c",
        margin=0
    ):

        pygmt.config(
            MAP_FRAME_TYPE="inside",
            FONT_TAG="2p",
            FONT_ANNOT_PRIMARY="8p,Times-Roman",
            MAP_ANNOT_OFFSET_PRIMARY ="2P" 
        )
        # inset 图内容
        fig.grdimage(
            grid="earth_relief_01m.grd",
            region=region1,
            projection="M?", 
            shading=True,
            cmap="elevation",
            frame=["a10,4", "WSlb"],
            transparency=40,
            verbose=True
        )

        # 添加文字
        fig.text(x=90, y=33, text="Tibetan Plateau", font="10p,Times-Roman,black", fill="white",
                 verbose=True)
        # 红框区域
        region = region2
        rectangle = [[region2[0], region2[2], region2[1], region2[3]]]
        # 添加红框
        fig.plot(
            data=[[region2[0], region2[2], region2[1], region2[3]]] , 
            style="r+s", 
            pen="2p,red", 
            close=True,
            verbose=True
        )


def data_class(df,vn_name="insar_ve", ve_name="insar_vn"):
    # ep_data_name = r"epc\VENall.csv"
    data = pd.DataFrame()  
    # lon lat insar_ve insar_vn insar_vu
    data["lon"] = df["lon"]
    data["lat"] = df["lat"]
    data["dx"] = df[vn_name]
    data["dy"] = df[ve_name]
    # data["station"] = df["station"]

    return data

'''
@description: 对 data 中的 dx/dy 字段进行插值，返回插值后的经纬度网格和速度网格
@Author: QiLan Gao
@Date: 2025-09-20 11:36:01
@return {*}
@param {*} data: 包含 'lon','lat','dx','dy' 的 DataFrame
@param {*} res: 分辨率
'''
def interpolate_velocity(data, res=900):

    x = data["lon"]
    y = data["lat"]
    dx = data["dx"]
    dy = data["dy"]

    # 构建规则网格
    grid_x, grid_y = np.meshgrid(
        np.linspace(x.min(), x.max(), res),
        np.linspace(y.min(), y.max(), res)
    )

    # 插值
    grid_dx = griddata((x, y), dx, (grid_x, grid_y), method='cubic')
    grid_dy = griddata((x, y), dy, (grid_x, grid_y), method='cubic')

    return grid_x, grid_y, grid_dx, grid_dy

'''
@description: 保存插值后的速度场为 xyz 格式文件
@Author: QiLan Gao
@Date: 2025-09-20 11:36:46
@return {*}
@param {*} grid_x: 纬度网格
@param {*} grid_y: 纬度网格
@param {*} grid_dx: 东向速度网格
@param {*} grid_dy: 北向速度网格
@param {*} filename: 输出文件名
'''
def save_quiver_xyz(grid_x, grid_y, grid_dx, grid_dy, filename='interpolated_velocity.insarxyz'):
    df_out = pd.DataFrame({
        'lon': grid_x.flatten(),
        'lat': grid_y.flatten(),
        've': grid_dx.flatten(),
        'vn': grid_dy.flatten()
    })
    df_out.dropna().to_csv(filename, sep=',', index=False, header=False)
    return df_out


'''
@description: 绘图
@Author: QiLan Gao
@Date: 2025-09-20 11:37:25
@return {*}
'''
def draw_pygmt():

    # # 速度场数据
    datadf =read_file.read_gnss_pd(r"insar_data.insatdat")
    data = data_class(datadf)
    grid_x, grid_y, grid_dx, grid_dy =interpolate_velocity(data,res=50)
    data = save_quiver_xyz(grid_x, grid_y, grid_dx, grid_dy)
    velo_size =0.5

    # 区域与投影设置
    region = [min(data["lon"])-0.1,max(data["lon"])+0.1 ,min(data["lat"])-0.1 ,max(data["lat"])+0.1 ]
    # 大区域
    # region =[99.5,110,30.5,40.5]
    # region =[101.5,108.5,34,38.5]
    projection = "M20c"
    # gmt makecpt -Celevation -T-0/6000/10
    # 创建色标，规定色标范围
    myelevation = pygmt.makecpt(
        cmap="elevation", 
        series=[0, 6000, 10], 
        continuous=True
    )

    #============================================
    # 创建图形对象
    #============================================
    fig = pygmt.Figure()
    # 配置全局字体、边框样式
    pygmt.config(
        MAP_FRAME_TYPE="fancy",
        FONT_TAG="12p,Times-Roman",
        FONT_ANNOT_PRIMARY="12p,Times-Roman,black",
    )

    #============================================
    # 地形背景图 + 光照
    #============================================
    fig.grdimage(
        grid="earth_relief_15s.grd",  # 本地文件或 @earth_relief_15s
        region=region,
        projection=projection,
        shading="+a-45+nt0.2+m0",  # 模拟 I+a-45+nt0.2+m0
        cmap=myelevation,
        frame=["a1f1", "WseN"],
        transparency=0,
        verbose=True
    )


    #============================================
    # 断层线
    #============================================
    fig.plot(data="fault_all_china.dat", pen="0.8p,GRAY60",verbose=True)


    #============================================
    # 海原断层
    #============================================
    # 显示图形
    fig.plot(
        data=r"Gmt_my_fault_HAIYU.gmt",
        pen="2.2p,#BF1D2D",
        verbose=True
    )

    #============================================
    # 加文字标注（站点名）
    #============================================
    # font_size = 4
    # text_data = data
    # fig.text(
    #     x=text_data["lon"],
    #     y=text_data["lat"],
    #     text=text_data["station"],
    #     font=f"{font_size}p,Times-Roman,black",
    #     offset="0.0c/0.0c",
    #     fill = "white",
    #     verbose=True,
    #     transparency=20
    # )

    #============================================
    # GNSS 速度场 
    #============================================
    vector_size = 0.2  # 矢量大小
    pen_size = 0.8
    velo_data = data
    fig.velo(
        data=velo_data,
        spec=f"e{velo_size}c/0.95/0",  # Se0.15c/0.95/0
        vector=f"{vector_size}c+e+h0+n",  # -A0.1c+e+h0+n
        pen=f"{pen_size}p,58/95/205",
        fill="58/95/205",
        verbose=True,
        transparency=0
    )
    
    # df = read_file.read_get_gnss_diff_simulation(r"model_gnss_all_station.gnssdat")
    # velo_data_model = data_class(df,vn_name="Ve_model", ve_name="Vn_model")
    # fig.velo(
    #     data=velo_data_model,
    #     spec=f"e{velo_size}c/0.95/0",  # Se0.15c/0.95/0
    #     vector=f"{vector_size}c+e+h0+n",  # -A0.1c+e+h0+n
    #     pen=f"{pen_size}p,red",
    #     fill="red",
    #     verbose=True,
    #     transparency=50
    # )
    #============================================
    # 右上角子图
    #============================================
    # 添加 inset 图（右上角）
    draw_inset(fig, region1=[71, 115, 24, 46],region2=[100, 110, 33, 40])


    #============================================
    # 图例
    #============================================
    fig.legend(
        spec="legend.txt",
        position="jBR+w4.0c+o0.1c/0.1c",
        box="16p,4+p1p+gwhite",
    )

    # df2=pd.read_csv("range_border_small.txt", sep=r"\s+")
    #============================================
    # 研究区虚线框
    #============================================
    # fig.plot(
    #     data=read_data("range_border_small.txt"), 
    #     pen="2.2p,255/2/147,- -A", 
    #     close=True,
    #     verbose=True
    # )

    # d=read_data("poumian_line.txt")
    # print(d)
    #============================================
    # 剖面线
    #============================================
    # fig.plot(
    #     data=read_data("poumian_line.txt"), 
    #     pen="2p,black,- -A", 
    #     verbose=True
    # )
    # with pygmt.config(FONT_ANNOT_PRIMARY="14p,Times-Roman"):
    #     fig.colorbar(
    #         frame="xa1000f500",
    #         position="x0.3c/0.5c+w5.5c/0.3c+h",
    #         cmap=myelevation,
    #         verbose=True
    #     )

    # #============================================
    # # 海原断层
    # #============================================
    # # 显示图形
    # fig.plot(
    #     data=r"Gmt_my_fault_HAIYU.gmt",
    #     pen="2.2p,#BF1D2D",
    #     verbose=True
    # )
    # 可选保存
    fig.savefig("insar_velocity_map.png")
    os.startfile('insar_velocity_map.png')


if __name__ == "__main__":
    # GNSS_data_name=r"数据汇总\GPS数据20250520\GNSS0520.txt"
    # ep_data_name = r"epc\VENall.csv"
    # # draw_matplotlib()  # 使用 Matplotlib 绘图
    # draw_pygmt(ep_data_name)  # 使用 PyGMT 绘图
    draw_pygmt()