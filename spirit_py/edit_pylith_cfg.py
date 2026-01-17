'''
@Description: 
@Author: QiLan Gao
@Date: 2025-09-26 11:59:52
@LastEditTime: 2025-09-28 17:30:10
@LastEditors: QiLan Gao
'''
import re
from pathlib import Path
import pandas as pd

def parse_cfg(filepath: str) -> dict:
    """
    读取 .cfg 文件，把 key=value 的行解析成字典。
    只处理类似 'key = value' 的行，保留注释和复杂结构原样。
    """
    config_dict = {}
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    for line in lines:
        # 去掉注释行和空行
        if line.strip().startswith("#") or not line.strip():
            continue
        # 匹配 key = value
        m = re.match(r"\s*([A-Za-z0-9_.]+)\s*=\s*(.+)", line)
        if m:
            key, value = m.groups()
            config_dict[key.strip()] = value.strip()
    return config_dict


def modify_times(filepath: str, initial_dt: str = None, start_time: str = None, end_time: str = None):
    """
    修改 cfg 文件里的时间参数：initial_dt, start_time, end_time
    数值传入时直接替换（带单位，如 '1*year'）
    """
    path = Path(filepath)
    text = path.read_text(encoding="utf-8").splitlines()

    def replace_line(line: str, key: str, new_val: str) -> str:
        if line.strip().startswith(key):
            return f"{key} = {new_val}"
        return line

    new_lines = []
    for line in text:
        if initial_dt and line.strip().startswith("initial_dt"):
            line = replace_line(line, "initial_dt", initial_dt)
        elif start_time and line.strip().startswith("start_time"):
            line = replace_line(line, "start_time", start_time)
        elif end_time and line.strip().startswith("end_time"):
            line = replace_line(line, "end_time", end_time)
        new_lines.append(line)

    # 写回文件
    path.write_text("\n".join(new_lines), encoding="utf-8")


def main(initial_dt=1,start_time=-1,end_time=10000):
    # 测试用：先解析
    cfg_file = "main_HaiYuan_amxwell.cfg"   # 这里换成你的文件路径
    cfg_dict = parse_cfg(cfg_file)
    print("原始参数：")
    print("initial_dt =", cfg_dict.get("initial_dt"))
    print("start_time =", cfg_dict.get("start_time"))
    print("end_time   =", cfg_dict.get("end_time"))

    # 修改并写回
    modify_times(cfg_file, initial_dt=f"{initial_dt}*year", start_time=f"{start_time}*year", end_time=f"{end_time}*year")

    # 再读一遍看看结果
    cfg_dict2 = parse_cfg(cfg_file)
    print("\n修改后参数：")
    print("initial_dt =", cfg_dict2.get("initial_dt"))
    print("start_time =", cfg_dict2.get("start_time"))
    print("end_time   =", cfg_dict2.get("end_time"))


if __name__ == "__main__":
    time_ = pd.read_csv('time.txt',sep='\t',header=None)
    main(initial_dt=3,start_time=-3,end_time=6999)
