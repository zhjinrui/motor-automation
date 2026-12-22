# d = {'number':[],'name':[],'type':[],'solution_method':[],'rpm':[],'stop_time':[],
#     'time_step':[],'out_cir':[],'coil_terminal':[]}
# d['number'] = ['1','2','3','4','5','-','-']
# d['name'] = ['1_RMxprtDesign','2_Maxwell_2D_Transient','3_Maxwell_2D_OpenCircuitBackEmf',
#     '4_Maxwell_2D_CoggingTorque','5_Maxwell_3D_Transient','MaxCir1','MaxCir2']
# d['type'] = ['RMxprt','Maxwell 2D','Maxwell 2D','Maxwell 2D','Maxwell 3D',
#     'Maxwell Circuit','Maxwell Circuit']
# d['solution_method'] = ['GRM（解析）','瞬态','瞬态','瞬态','瞬态','电路','电路']
# d['rpm'] = ['-','3600rpm','3600rpm','0.2deg/s','3600rpm','-','-']
# d['stop_time'] = ['-','0.0833s','0.0125s','360s','0.0833s','-','-']
# d['time_step'] = ['-','80µs','80µs','1s','80µs','-','-']
# d['out_cir'] = ['-','MaxCir2','MaxCir2','MaxCir2','MaxCir1','-','-']
# d['coil_terminal'] = [0,12,12,12,24,0,0]
# print(f"{'序号':^9}",f"{'设计名':^35}",f"{'类型':^20}",f"{'求解':^12}",f"{'转速':^10}",
#     f"{'停止时间':^10}",f"{'时间步':^10}",f"{'外电路':^10}",f"{'线圈终端':^10}")
# for i in range(len(d['number'])):
#     print(f"{d['number'][i]:^10}",f"{d['name'][i]:^35}",f"{d['type'][i]:^24}",
#         f"{d['solution_method'][i]:^10}",f"{d['rpm'][i]:^14}",f"{d['stop_time'][i]:^10}",
#         f"{d['time_step'][i]:^12}",f"{d['out_cir'][i]:^12}",
#         f"{d['coil_terminal'][i]:^12}")



import unicodedata

def dw(s: str) -> int:
    """字符串的显示宽度：中文算 2，英文算 1"""
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in str(s))

def pad(s, width, align="^") -> str:
    s = str(s)
    total = max(width - dw(s), 0)
    if align == "^":
        left = total // 2
    elif align == ">":
        left = total
    else:
        left = 0
    return " " * left + s + " " * (total - left)
KEYS   = ["no", "name", "type", "solver", "rpm", "stop", "step", "circuit", "terminals"]
# TITLES   = ["no", "name", "type", "solver", "rpm", "stop", "step", "circuit", "terminals"]
TITLES = ["序号", "设计名", "类型", "求解", "转速", "停止时间", "时间步", "外电路", "线圈终端"]
WIDTHS = [6, 34, 16, 12, 10, 9, 8, 9, 8]
#             ↑type       ↑solver

designs = [
    {"no": "1", "name": "1_RMxprtDesign", "type": "RMxprt", "solver": "GRM（解析）",
     "rpm": "-", "stop": "-", "step": "-", "circuit": "-", "terminals": 0},
    {"no": "2", "name": "2_Maxwell_2D_Transient", "type": "Maxwell 2D", "solver": "瞬态",
     "rpm": "3600rpm", "stop": "0.0833s", "step": "80µs", "circuit": "MaxCir2", "terminals": 12},
    {"no": "3", "name": "3_Maxwell_2D_OpenCircuitBackEmf", "type": "Maxwell 2D", "solver": "瞬态",
     "rpm": "3600rpm", "stop": "0.0125s", "step": "80µs", "circuit": "MaxCir2", "terminals": 12},
    {"no": "4", "name": "4_Maxwell_2D_CoggingTorque", "type": "Maxwell 2D", "solver": "瞬态",
     "rpm": "0.2deg/s", "stop": "360s", "step": "1s", "circuit": "MaxCir2", "terminals": 12},
    {"no": "5", "name": "5_Maxwell_3D_Transient", "type": "Maxwell 3D", "solver": "瞬态",
     "rpm": "3600rpm", "stop": "0.0833s", "step": "80µs", "circuit": "MaxCir1", "terminals": 24},
    {"no": "-", "name": "MaxCir1", "type": "Maxwell Circuit", "solver": "电路",
     "rpm": "-", "stop": "-", "step": "-", "circuit": "-", "terminals": 0},
    {"no": "-", "name": "MaxCir2", "type": "Maxwell Circuit", "solver": "电路",
     "rpm": "-", "stop": "-", "step": "-", "circuit": "-", "terminals": 0},
]
print("".join(pad(t, w) for t, w in zip(TITLES, WIDTHS)))
for r in designs:
    print("".join(pad(r[k], w) for k, w in zip(KEYS, WIDTHS)))