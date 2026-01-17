# from dataclasses import dataclass
# from typing import List, Tuple

# @dataclass
# class Segment:
#     name: str
#     x_rep: float             # 直接用作输出的 X
#     strike_slip: float       # 走滑（mm/yr；左旋为负）
#     dip_slip: float          # 倾滑（mm/yr）
#     opening: float           # 开合（mm/yr）
#     z_lock: float            # 闭锁深度（km；正数视为深度大小，会转成负值）
#     t0: float = 0.0          # 起始时间（yr）

# class HaiyuanSlipDB:
#     def __init__(self, segments: List[Segment], y0: float = 0.0, eps: float = 0.01):
#         # 统一：z 向下为负
#         self.segments = []
#         for s in segments:
#             z = -abs(s.z_lock)
#             self.segments.append(Segment(s.name, s.x_rep, s.strike_slip, s.dip_slip, s.opening, z, s.t0))
#         # 按 X 升序输出
#         self.segments.sort(key=lambda s: s.x_rep)
#         self.y0 = y0
#         self.eps = float(eps)

#     # ====== 小工具：紧凑数值格式 ======
#     @staticmethod
#     def _fmt_float_compact(v: float, ndigits: int = 6) -> str:
#         """最多 ndigits 位小数，去除多余 0 和小数点"""
#         s = f"{v:.{ndigits}f}"
#         if "." in s:
#             s = s.rstrip("0").rstrip(".")
#         return s

#     @staticmethod
#     def _fmt_z(z: float) -> str:
#         """Z 的特定格式：若恰好 *.00 -> 一位小数；否则两位（如 -4.01）"""
#         s2 = f"{z:.2f}"
#         # 如果是 *.00，就留一位小数
#         if s2.endswith("00"):
#             return f"{z:.1f}"
#         return s2

#     def auto_z_planes(self, include_zero: bool = True) -> List[float]:
#         """自动生成 Z 层：{0, z_lock, z_lock-ε} 的并集，按降序返回"""
#         zs = set()
#         if include_zero:
#             zs.add(0.0)
#         for s in self.segments:
#             zs.add(s.z_lock)
#             zs.add(s.z_lock - self.eps)
#         return sorted(zs, reverse=True)

#     def generate_rows(
#         self,
#         z_planes: List[float] | None = None,
#         z_major: bool = True
#     ) -> List[Tuple[float, float, float, float, float, float, float]]:
#         if z_planes is None:
#             z_planes = self.auto_z_planes(include_zero=True)

#         rows = []
#         if z_major:
#             # 先 Z 后 X（与你的文件格式一致）
#             for z in z_planes:
#                 for s in self.segments:
#                     if z >= s.z_lock:
#                         ss, ds, op = s.strike_slip, s.dip_slip, s.opening
#                     else:
#                         ss, ds, op = 0.0, 0.0, 0.0
#                     rows.append((s.x_rep, self.y0, z, ss, ds, op, s.t0))
#         else:
#             # 可选：先 X 后 Z
#             for s in self.segments:
#                 for z in z_planes:
#                     if z >= s.z_lock:
#                         ss, ds, op = s.strike_slip, s.dip_slip, s.opening
#                     else:
#                         ss, ds, op = 0.0, 0.0, 0.0
#                     rows.append((s.x_rep, self.y0, z, ss, ds, op, s.t0))
#         return rows

#     # ====== 写出：SimpleGridDB 头 + 坐标列表 + 数据表 ======
#     def save_simplegrid(
#         self,
#         path: str,
#         rows: List[Tuple[float, float, float, float, float, float, float]],
#         z_planes: List[float],
#         x_list: List[float] | None = None,
#         value_name_left: str = "slip_rate_left_lateral"  # 统一正确拼写
#     ):
#         """
#         在文件开头写 SimpleGridDB 头部与坐标列表（x/y/z），之后写出数据表（与你之前 save_ascii 的表一致）。
#         """
#         # 1) 坐标列表
#         if x_list is None:
#             # 取 segments 的 x_rep（已按 x 排序）
#             x_list = [s.x_rep for s in self.segments]
#         # y 只有一个
#         y_list = [self.y0]

#         num_x = len(x_list)
#         num_y = len(y_list)
#         num_z = len(z_planes)

#         # 2) 头部 & 坐标行
#         header_block = (
#             "// This spatial database specifies the distribution of slip rate\n"
#             "// associated with aseismic creep on the interface between the mantle\n"
#             "// and the subducting oceanic crust.\n"
#             "//\n"
#             "// We specify a uniform creep rate below a depth of 50 km, tapering to\n"
#             "// 0 at a depth of 30 km.\n"
#             "#SPATIAL_GRID.ascii 1\n"
#             "SimpleGridDB {\n"
#             f"  num-x = {num_x}\n"
#             f"  num-y = {num_y}\n"
#             f"  num-z = {num_z}\n"
#             "  num-values = 4\n"
#             f"  value-names =  {value_name_left}  slip_rate_reverse  slip_rate_opening  initiation_time\n"
#             "  value-units =  mm/year  mm/year  mm/year  year\n"
#             "  space-dim = 3\n"
#             "  cs-data = cartesian {\n"
#             "    to-meters = 1.0e+3 //  km\n"
#             "    space-dim = 3\n"
#             "  } // cs-data\n"
#             "} // SimpleGridDB\n"
#         )

#         # 3) 坐标行（紧跟其后）
#         xs_str = " ".join(self._fmt_float_compact(x) for x in x_list)
#         ys_str = " ".join(self._fmt_float_compact(y) for y in y_list)
#         zs_str = " ".join(self._fmt_z(z) for z in z_planes)

#         coord_block = (
#             f"\n// x coordinate\n{xs_str}\n\n"
#             f"// y coordinate\n{ys_str}\n\n"
#             f"// z coordinate\n{zs_str}\n\n"
#         )

#         # 4) 数据列表列名（与你原先的注释头一致、但拼写已修正）
#         data_header = (
#             "// Columns are\n"
#             "// (1) x coordinate (km)\n"
#             "// (2) y coordinate (km)\n"
#             "// (3) z coordinate (km)\n"
#             f"// (4) {value_name_left} (mm/yr)\n"
#             "// (5) slip_rate_reverse (mm/yr)\n"
#             "// (6) slip_rate_opening (mm/yr)\n"
#             "// (7) initiation_time (yr)\n"
#         )

#         # 5) 写出
#         with open(path, "w", encoding="utf-8") as f:
#             f.write(header_block)
#             f.write(coord_block)
#             f.write(data_header)

#             # 自适应列宽
#             wx = max(9, max(len(f"{x:.3f}") for x,_,_,_,_,_,_ in rows))
#             wy = max(9, max(len(f"{y:.3f}") for _,y,_,_,_,_,_ in rows))
#             wz = max(9, max(len(f"{z:.2f}") for _,_,z,_,_,_,_ in rows))
#             wsl = max(8, max(len(f"{sl:.2f}") for *_, sl, _, _, _ in rows))
#             wsr = max(8, max(len(f"{sr:.2f}") for *_, _, sr, _, _ in rows))
#             wso = max(8, max(len(f"{so:.2f}") for *_, _, _, so, _ in rows))
#             wt0 = max(8, max(len(f"{t0:.2f}") for *_, t0 in rows))

#             for x, y, z, sl, sr, so, t0 in rows:
#                 # 规范 -0.00 → 0.00
#                 if abs(sl) < 5e-13: sl = 0.0
#                 if abs(sr) < 5e-13: sr = 0.0
#                 if abs(so) < 5e-13: so = 0.0
#                 if abs(t0) < 5e-13: t0 = 0.0
#                 f.write(
#                     f"{x:>{wx}.3f} {y:>{wy}.3f} {z:>{wz}.3f} "
#                     f"{sl:>{wsl}.2f} {sr:>{wsr}.2f} {so:>{wso}.2f} {t0:>{wt0}.2f}\n"
#                 )

# # ===== 用法示例 =====
# if __name__ == "__main__":
#     #409.197 454.78793 514.833284  570.430834  627.140335  679.402032  745.007141  761.687
#     # // y coordinate
#     # 0.0
#     # // z coordinate
#     # 0.0 -4.0 -4.01  -5.0 -5.01  -10.0  -10.01 -15.0  -15.01 -20.0  -20.01 -21.0  -21.01
#     segs = [
#         Segment("S1", x_rep=409.197,   strike_slip=-5.08, dip_slip=-0.0, opening=0.0, z_lock=-4.73, t0=0.0),
#         Segment("S2", x_rep=454.78793,   strike_slip=-5.08, dip_slip= 0.0, opening=0.0, z_lock=-4.73, t0=0.0),
#         Segment("S3", x_rep=514.833284,   strike_slip=-6.03, dip_slip= 0.0, opening=0.0, z_lock= -20.9,  t0=0.0),  # 正数会变成 -6.0
#         Segment("S4", x_rep=570.430834,   strike_slip=-6.03, dip_slip=-0.0, opening=0.0, z_lock=-3.0, t0=0.0),
#         Segment("S5", x_rep=627.140335,   strike_slip=-6.44, dip_slip=-0.0, opening=0.0, z_lock=-7.74, t0=0.0),
#         Segment("S6", x_rep=679.402032,   strike_slip=-3.56, dip_slip=-0.0, opening=0.0, z_lock=-13.19, t0=0.0),
#         Segment("S7", x_rep=745.007141,   strike_slip=-2.72, dip_slip=-0.0, opening=0.0, z_lock=-18.66, t0=0.0),
#         Segment("S8", x_rep=761.687,   strike_slip=-2.72, dip_slip=-0.0, opening=0.0, z_lock=-20.9, t0=0.0),
#     ]
#     db = HaiyuanSlipDB(segs, y0=0.0, eps=0.01)

#     # 自动 z-planes（例：0, -4, -4.01, -5, -5.01, -6, -6.01, -7, -7.01, -8, -8.01, -9, -9.01）
#     z_planes = db.auto_z_planes(include_zero=True)

#     # 生成数据行（Z 优先，X 固定为各段 x_rep）
#     rows = db.generate_rows(z_planes=z_planes, z_major=True)

#     # 写出：先 SimpleGridDB 头 + 坐标行，再写数据
#     out_path = "haiyuan_points.ascii"
#     db.save_simplegrid(out_path, rows, z_planes)

#     print("已写出", len(rows), "行；Z 层：", z_planes)


from dataclasses import dataclass
from typing import List, Tuple, Callable
import math
import numpy as np
import numpy as np
import matplotlib.pyplot as plt
import csv


@dataclass
class Segment:
    name: str
    x_rep: float             # 段代表位置 (km)，用于确定分界中点
    strike_slip: float       # 走滑 back-slip（mm/yr；左旋背滑为负）
    dip_slip: float          # 倾滑（mm/yr）
    opening: float           # 开合（mm/yr）
    z_lock: float            # 闭锁深度（km；传入正值即可）
    t0: float = 0.0          # 起始时间（yr）

class HaiyuanSlipDB:
    def __init__(self, segments: List[Segment], y0: float = 0.0):
        # 统一：内部用 z_lock<0（向下为负）
        self.segments = []
        for s in segments:
            z = -abs(s.z_lock)
            self.segments.append(Segment(s.name, s.x_rep, s.strike_slip, s.dip_slip, s.opening, abs(z), s.t0))
        self.segments.sort(key=lambda s: s.x_rep)
        self.y0 = y0

        # 预计算分界中点
        self.boundaries = []
        for a, b in zip(self.segments[:-1], self.segments[1:]):
            self.boundaries.append(0.5*(a.x_rep + b.x_rep))

    # ---------- 平滑核：沿 x 的余弦过渡 ----------
    @staticmethod
    def _cos_blend(v1: float, v2: float, t: float) -> float:
        """t∈[0,1]"""
        return v1 + 0.5*(v2 - v1)*(1 - math.cos(math.pi*t))

    def _blend_along_x(self, x: float, getter: Callable[[Segment], float], w: float) -> float:
        """
        在每个分界 ±w 内对属性做余弦平滑；段中部保持常数。
        getter: 取某段属性的函数，如 lambda s: s.strike_slip
        w: 过渡半宽 (km)
        """
        # 找到 x 所在的“基础段”
        segs = self.segments
        # 默认取最近代表点的段
        idx = min(range(len(segs)), key=lambda i: abs(segs[i].x_rep - x))
        base = getter(segs[idx])

        # 检查左右是否落在某个分界的过渡带内
        for i, xc in enumerate(self.boundaries):
            if x < xc - w or x > xc + w:
                continue
            # 左侧段 i，对应 segs[i]；右侧段 i+1
            left_v  = getter(segs[i])
            right_v = getter(segs[i+1])
            t = (x - (xc - w)) / (2*w)  # 归一化到 [0,1]
            return self._cos_blend(left_v, right_v, t)

        return base

    # ---------- 竖向 taper（每个 x 拥有自己的 z_lock(x)） ----------
    def _zlock_of_x(self, x: float, w: float) -> float:
        """闭锁深度也允许在段界处平滑；返回负值（km，向下）"""
        # 注意：段里存的是正值深度
        get_z = lambda s: -abs(s.z_lock)
        return self._blend_along_x(x, get_z, w)

    @staticmethod
    def _vertical_taper(z: float, z1: float, z2: float) -> float:
        """
        竖向余弦 taper：
        z1(较浅) -> 因子1； z2(较深) -> 因子0；区间外分别钳制
        坐标向下为负，故 z1 > z2（例如 -15 > -20）
        """
        if z >= z1:  # 更浅
            return 1.0
        if z <= z2:  # 更深
            return 0.0
        t = (z - z2) / (z1 - z2)  # 映射到 (0,1)
        return 0.5*(1 - math.cos(math.pi*t))

    # ---------- 生成规则网格并填值 ----------
    def generate_simplegrid(
        self,
        x_min: float | None = None,
        x_max: float | None = None,
        dx: float = 5.0,                # X 向采样间距 (km)
        z_top: float = 0.0,             # 顶部 (km，上浅为0)
        z_bottom: float | None = None,  # 底部 (km，负值)
        dz: float = 1.0,                # Z 向采样间距 (km)
        w_x: float = 15.0,              # 段界 X 向过渡半宽 (km)
        dz_taper: float = 5.0,          # 竖向 taper 厚度 (km)
        smooth_reverse_opening: bool = True
    ):
        segs = self.segments
        if x_min is None: x_min = min(s.x_rep for s in segs)
        if x_max is None: x_max = max(s.x_rep for s in segs)
        if z_bottom is None: z_bottom = -max(s.z_lock for s in segs) - 5.0  # 再深一点
        # 构造坐标
        x_list = np.arange(x_min, x_max + 0.5*dx, dx).tolist()
        y_list = [self.y0]
        z_list = np.arange(z_top, z_bottom - 0.5*dz, -dz).tolist()  # 0, -1, -2, ...

        rows = []
        for z in z_list:
            for x in x_list:
                # x 处的平滑参数
                sL = self._blend_along_x(x, lambda s: s.strike_slip, w_x)
                sD = self._blend_along_x(x, lambda s: s.dip_slip,   w_x)
                sO = self._blend_along_x(x, lambda s: s.opening,    w_x)
                t0 = self._blend_along_x(x, lambda s: s.t0,         w_x)

                # x 处的平滑闭锁深度
                z_lock_x = self._zlock_of_x(x, w_x)  # 负值
                z1 = z_lock_x + dz_taper  # 更浅（数值更大）
                z2 = z_lock_x             # 更深（更负）

                # 竖向因子（上浅=1，闭锁=0）
                fz = self._vertical_taper(z, z1, z2)

                # 只对走滑 *必须* 乘竖向因子；倾滑/开合若要保留，也乘（更连续）
                sl = sL * fz
                sr = sD * fz if smooth_reverse_opening else sD
                so = sO * fz if smooth_reverse_opening else sO

                # 清理 -0.0
                if abs(sl) < 1e-12: sl = 0.0
                if abs(sr) < 1e-12: sr = 0.0
                if abs(so) < 1e-12: so = 0.0
                if abs(t0) < 1e-12: t0 = 0.0

                rows.append((x, y_list[0], z, sl, sr, so, t0))

        return x_list, y_list, z_list, rows

    # ---------- 写 SimpleGridDB ----------
    @staticmethod
    def _fmt_list(vals, nd=6):
        def ff(v):
            s = f"{v:.{nd}f}"
            return s.rstrip('0').rstrip('.') if '.' in s else s
        return " ".join(ff(v) for v in vals)

    def save_simplegrid(self, path: str, x_list, y_list, z_list, rows,
                        value_name_left: str = "slip_rate_left_lateral"):
        header = (
            "#SPATIAL_GRID.ascii 1\n"
            "SimpleGridDB {\n"
            f"  num-x = {len(x_list)}\n"
            f"  num-y = {len(y_list)}\n"
            f"  num-z = {len(z_list)}\n"
            "  num-values = 4\n"
            f"  value-names =  {value_name_left}  slip_rate_reverse  slip_rate_opening  initiation_time\n"
            "  value-units =  mm/year  mm/year  mm/year  year\n"
            "  space-dim = 3\n"
            "  cs-data = cartesian {\n"
            "    to-meters = 1.0e+3 //  km\n"
            "    space-dim = 3\n"
            "  } // cs-data\n"
            "} // SimpleGridDB\n\n"
        )
        with open(path, "w", encoding="utf-8") as f:
            f.write(header)
            f.write("// x coordinate\n" + self._fmt_list(x_list) + "\n\n")
            f.write("// y coordinate\n" + self._fmt_list(y_list) + "\n\n")
            f.write("// z coordinate\n" + self._fmt_list(z_list, nd=2) + "\n\n")
            f.write("// Columns are\n"
                    "// (1) x coordinate (km)\n"
                    "// (2) y coordinate (km)\n"
                    "// (3) z coordinate (km)\n"
                    f"// (4) {value_name_left} (mm/yr)\n"
                    "// (5) slip_rate_reverse (mm/yr)\n"
                    "// (6) slip_rate_opening (mm/yr)\n"
                    "// (7) initiation_time (yr)\n")
            # 自适应列宽
            for x, y, z, sl, sr, so, t0 in rows:
                f.write(f"{x:10.3f} {y:7.3f} {z:7.2f} {sl:9.3f} {sr:9.3f} {so:9.3f} {t0:9.3f}\n")

import numpy as np
import matplotlib.pyplot as plt
import csv

def _cell_edges(vals: list[float]) -> np.ndarray:
    """由中心点生成单元边界（允许非等间距和降序序列）"""
    v = np.asarray(vals, dtype=float)
    edges = np.empty(v.size + 1, dtype=float)
    # 中间边界取相邻中心的中点
    edges[1:-1] = 0.5 * (v[:-1] + v[1:])
    # 两端外推
    edges[0]  = v[0]  - 0.5 * (v[1]  - v[0])
    edges[-1] = v[-1] + 0.5 * (v[-1] - v[-2])
    return edges

# ---------- 可视化 ----------
def visualize_db(db: HaiyuanSlipDB,
                 dx=5.0, dz=1.0, w_x=15.0, dz_taper=5.0,
                 z_bottom=None,
                 save_prefix: str | None = None,
                 show: bool = True,
                 smooth_reverse_opening: bool = True,
                 overlay_zlock: bool = True):
    """
    生成平滑数据库并可视化：
    - 图1：x–z 走滑 back-slip 热力图（用单元边界渲染，不会错位）
    - 图2：沿走向闭锁深度 z_lock(x) 曲线
    可选保存：{save_prefix}_slip.png / {save_prefix}_zlock.png / {save_prefix}_preview.csv
    """
    # 1) 生成规则网格 + 数据行
    x_list, y_list, z_list, rows = db.generate_simplegrid(
        dx=dx, dz=dz, w_x=w_x, dz_taper=dz_taper,
        z_bottom=z_bottom,
        smooth_reverse_opening=smooth_reverse_opening
    )

    # 2) 将 rows 重组为网格（z 为外层循环，x 为内层）
    nx, nz = len(x_list), len(z_list)
    SL = np.zeros((nz, nx), dtype=float)   # strike-slip
    SR = np.zeros((nz, nx), dtype=float)   # reverse
    SO = np.zeros((nz, nx), dtype=float)   # opening

    k = 0
    for j in range(nz):
        for i in range(nx):
            _, _, _, sl, sr, so, _ = rows[k]
            SL[j, i] = sl
            SR[j, i] = sr
            SO[j, i] = so
            k += 1

    # 3) 计算沿走向的平滑闭锁深度 z_lock(x)（负值，向下）
    zlock_line = np.array([db._zlock_of_x(x, w_x) for x in x_list])

    # 4) 用“单元边界”作图，避免半格偏移
    x_edges = _cell_edges(x_list)
    z_edges = _cell_edges(z_list)  # 注意：z_list 是递减序列也没问题

    # 图1：x–z 走滑热力图（用边界）
    plt.figure()
    # shading='flat' 搭配边界数组 (len = n+1)
    plt.pcolormesh(x_edges, z_edges, SL, shading='flat')
    plt.colorbar(label="slip_rate_left_lateral (mm/yr)")
    plt.xlabel("x (km)")
    plt.ylabel("z (km; down is negative)")
    plt.title("Smoothed strike-slip back-slip (x–z)")
    if save_prefix:
        plt.savefig(f"{save_prefix}_slip.png", dpi=200, bbox_inches="tight")
    if show:
        plt.show()
    else:
        plt.close()

    # 图2：z_lock(x) 曲线
    plt.figure()
    plt.plot(x_list, zlock_line, lw=2)
    plt.grid(True, ls="--", alpha=0.4)
    plt.xlabel("x (km)")
    plt.ylabel("z_lock(x) (km; negative)")
    plt.title("Smoothed locking depth along strike")
    if save_prefix:
        plt.savefig(f"{save_prefix}_zlock.png", dpi=300, bbox_inches="tight")
    if show:
        plt.show()
    else:
        plt.close()

    # 5) 可选导出一个稀疏预览 CSV（方便肉眼核对）
    if save_prefix:
        with open(f"{save_prefix}_preview.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["x_km", "z_km", "left_lateral", "reverse", "opening"])
            for j, z in enumerate(z_list):
                for i, x in enumerate(x_list):
                    if (j % max(1, int(4)) == 0) and (i % max(1, int(4)) == 0):
                        w.writerow([x, z, SL[j, i], SR[j, i], SO[j, i]])

    return {
        "x": x_list, "z": z_list,
        "SL": SL, "SR": SR, "SO": SO,
        "zlock_line": zlock_line,
        "rows": rows,
    }



def check_vertical_profile(db, xs_to_check, dx=0.5, dz=0.5, w_x=10.0, dz_taper=1.0,show=True):
    x_list, y_list, z_list, rows = db.generate_simplegrid(
        dx=dx, dz=dz, w_x=w_x, dz_taper=dz_taper, smooth_reverse_opening=True
    )
    nx, nz = len(x_list), len(z_list)
    SL = np.zeros((nz, nx))
    k = 0
    for j in range(nz):
        for i in range(nx):
            _, _, _, sl, _, _, _ = rows[k]
            SL[j, i] = sl
            k += 1

    for xq in xs_to_check:
        i = int(np.argmin(np.abs(np.array(x_list) - xq)))
        z = np.array(z_list)
        sl = SL[:, i]
        # 估算该列的 z_lock(x) 与 taper 上界
        zlock = db._zlock_of_x(x_list[i], w_x)
        z1 = zlock + dz_taper
        plt.figure()
        plt.step(sl, z, where="mid")
        plt.axhline(zlock, ls="--", lw=1, label="z_lock")
        plt.axhline(z1, ls="--", lw=1, label="z_lock + dz_taper")
        plt.gca().invert_yaxis()
        plt.title(f"x={x_list[i]:.2f} km  (expected taper ≈ {dz_taper} km)")
        plt.xlabel("slip_rate_left_lateral (mm/yr)")
        plt.ylabel("z (km)")
        plt.legend()
        plt.savefig(f"vertical_profile_x{x_list[i]:.2f}.png", dpi=200, bbox_inches="tight")
        if show:
            plt.show()

# 绘制倾滑热力图
def visualize_dip(db: HaiyuanSlipDB,
                  x_list=None, z_list=None, rows=None,   # 若三者为 None，则按下方参数自动生成
                  dx=0.5, dz=0.5, w_x=15.0, dz_taper=3.0,
                  z_bottom=None,
                  save_prefix: str | None = None,
                  show: bool = True,
                  overlay_zlock: bool = True):
    """
    画倾滑（slip_rate_reverse）x–z 热力图。
    用法1（直接用现成的网格/数据）:
        visualize_dip(db, x_list=x_list, z_list=z_list, rows=rows, w_x=w_x, dz_taper=dz_taper)
    用法2（本函数内部生成数据）:
        visualize_dip(db, dx=0.5, dz=0.5, w_x=15.0, dz_taper=3.0)

    保存文件名：{save_prefix}_dip.png
    """
    import numpy as np
    import matplotlib.pyplot as plt

    # --- 若未提供 rows/x/z，则内部生成 ---
    if rows is None or x_list is None or z_list is None:
        x_list, _, z_list, rows = db.generate_simplegrid(
            dx=float(dx), dz=float(dz), w_x=float(w_x), dz_taper=float(dz_taper),
            z_bottom=z_bottom, smooth_reverse_opening=True
        )

    # --- 重组网格：取倾滑 SR ---
    nx, nz = len(x_list), len(z_list)
    SR = np.zeros((nz, nx), dtype=float)
    k = 0
    for j in range(nz):
        for i in range(nx):
            _, _, _, _, sr, _, _ = rows[k]
            SR[j, i] = sr
            k += 1

    # # --- 计算 z_lock(x) 用于叠加（可选） ---
    # zlock_line = np.array([db._zlock_of_x(x, float(w_x)) for x in x_list]) if overlay_zlock else None

    # --- 单元边界（避免半格偏移） ---
    def _cell_edges(vals):
        v = np.asarray(vals, dtype=float)
        e = np.empty(v.size + 1, dtype=float)
        e[1:-1] = 0.5*(v[:-1] + v[1:])
        e[0]  = v[0]  - 0.5*(v[1]  - v[0])
        e[-1] = v[-1] + 0.5*(v[-1] - v[-2])
        return e

    x_edges = _cell_edges(x_list)
    z_edges = _cell_edges(z_list)

    # --- 画图 ---
    plt.figure()
    plt.pcolormesh(x_edges, z_edges, SR, shading='flat')
    plt.colorbar(label="slip_rate_reverse (mm/yr)")
    plt.xlabel("x (km)")
    plt.ylabel("z (km; down is negative)")
    plt.title("Smoothed dip-slip (reverse) back-slip (x–z)")
    # if zlock_line is not None:
    #     plt.plot(x_list, zlock_line, lw=2, label="z_lock(x)")
    #     plt.legend()
    if save_prefix:
        plt.savefig(f"{save_prefix}_dip_slip.png", dpi=300, bbox_inches="tight")
    if show:
        plt.show()
    else:
        plt.close()

# ------------------ 示例 ------------------
if __name__ == "__main__":
    segs = [
        Segment("P0",  409.197,   -5.08, -1.0, 0.0,  5.0),
        Segment("P9", 454.788,   -5.08, -1.0, 0.0,  5.0),
        Segment("P10", 514.833,   -6.03, -0.0, 0.0, 20.0),
        Segment("P11", 570.431,   -6.01, -0.0, 0.0,  3.0),
        Segment("P12", 627.140,   -6.44, -0.0, 0.0,  7.0),
        Segment("P13", 679.402,   -3.56, -1.0, 0.0, 13.0),
        Segment("P14", 745.007,   -3.72, -1.0, 0.0, 19.0),
        Segment("P99", 761.687,   -3.72, 0.0, 0.0, 19.0),
    ]

    db = HaiyuanSlipDB(segs, y0=0.0)

    dx=0.5           # X 采样间距
    dz=0.5           # Z 采样间距
    w_x=15.0        # 段界过渡半宽
    dz_taper=3.0
    # 生成“分段 + 段界平滑 + 竖向 taper”的规则网格
    x_list, y_list, z_list, rows = db.generate_simplegrid(
        dx=dx,           # X 采样间距
        dz=dz,           # Z 采样间距
        w_x=w_x,         # 段界过渡半宽（可调 10~25 km）
        dz_taper=dz_taper,     # 闭锁处竖向 taper 厚度（可调 3~10 km）
        z_bottom=None,    # 自动到最深闭锁以下
        smooth_reverse_opening=True
    )

    visualize_dip(db, dx=dx, dz=dz, w_x=w_x, dz_taper=dz_taper,
                save_prefix="haiyuan_smooth", show=False)
    
    out_path = "haiyuan_smooth.ascii"
    db.save_simplegrid(out_path, x_list, y_list, z_list, rows)
    print(f"写出 {out_path}：Nx={len(x_list)}, Nz={len(z_list)}, 总行={len(rows)}")
    # 生成 & 保存 SimpleGridDB
    out_path = "haiyuan_smooth.ascii"
    db.save_simplegrid(out_path, x_list, y_list, z_list, rows)

    # 一键可视化并导出 png/csv
    viz = visualize_db(
        db,
        dx=dx,           # X 采样间距
        dz=dz,           # Z 采样间距
        w_x=w_x,         # 段界过渡半宽（可调 10~25 km）
        dz_taper=dz_taper,     # 闭锁处竖向 taper 厚度（可调 3~10 km）
        save_prefix="haiyuan_smooth",   # 将保存 haiyuan_smooth_slip.png / _zlock.png / _preview.csv
        show=False,
        smooth_reverse_opening=True,
    )
    check_vertical_profile(db, xs_to_check=[500, 550, 650], dx=dx, dz=dz, w_x=w_x, dz_taper=dz_taper,show=False)
