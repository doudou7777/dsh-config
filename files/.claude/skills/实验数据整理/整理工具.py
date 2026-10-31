# -*- coding: utf-8 -*-
"""
实验数据整理工具函数库（配合 实验数据整理 skill 使用）
沉淀自预实验 Day1-4 / 前测 Day1-5 的实战经验
"""
import re, zipfile
import xml.etree.ElementTree as ET

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
MON = {'JAN': 1, 'FEB': 2, 'MAR': 3, 'APR': 4, 'MAY': 5, 'JUN': 6,
       'JUL': 7, 'AUG': 8, 'SEP': 9, 'OCT': 10, 'NOV': 11, 'DEC': 12}
# 姓名拼音 → 被试编号
NAME2SUBJ = {'wjw': '01', 'qt': '02', 'rj': '03', 'wwx': '04', 'xjc': '05',
             'zl': '06', 'xwj': '07', 'XWJ': '07', 'llb': '08', 'LLB': '08',
             'ly': '09', 'msy': '10', '07': '07', '08': '08', '09': '09', '10': '10'}
# 干电极/调控方案/第N次 → 干预轮次
ROUND_MAP = {'调控方案1': '干预一', '调控方案2': '干预二', '调控方案3': '干预三',
             '第1次': '干预一', '第2次': '干预二', '第3次': '干预三',
             '干电极1': '干预一', '方案1': '干预一', '第一次': '干预一',
             '上午': '干预一', '中午': '干预二', '下午': '干预二', '晚上': '干预三'}


def read_shared_strings(z):
    ss = []
    if 'xl/sharedStrings.xml' in z.namelist():
        root = ET.fromstring(z.read('xl/sharedStrings.xml'))
        for si in root.findall(f'{NS}si'):
            ss.append(''.join(t.text or '' for t in si.iter(NS + 't')))
    return ss


def sheet_target(z, sheet_name):
    """通过 workbook.xml 找 sheet 对应的 xml 路径"""
    wb = z.read('xl/workbook.xml').decode('utf-8', 'ignore')
    rels = z.read('xl/_rels/workbook.xml.rels').decode('utf-8', 'ignore')
    sheets = re.findall(r'<sheet[^>]*name="([^"]*)"[^>]*r:id="([^"]*)"[^>]*/?>', wb)
    rid2t = dict(re.findall(r'Id="([^"]+)"[^>]*Target="([^"]+)"', rels))
    for name, rid in sheets:
        if name.strip() == sheet_name:
            tgt = rid2t.get(rid, '').lstrip('/')
            return 'xl/' + tgt if not tgt.startswith('xl/') else tgt
    return None


def read_sheet(path, sheet_name):
    """读 xlsx(可能 .csv 扩展名) 的指定 sheet，返回行列表（每行为 {列字母: 值}）"""
    rows = []
    with zipfile.ZipFile(path) as z:
        ss = read_shared_strings(z)
        tgt = sheet_target(z, sheet_name)
        if tgt is None or tgt not in z.namelist():
            return None
        root = ET.fromstring(z.read(tgt))
        for row in root.iter(NS + 'row'):
            cells = {}
            for c in row.findall(NS + 'c'):
                col = re.match(r'[A-Z]+', c.get('r', '')).group(0)
                t = c.get('t')
                v = c.find(NS + 'v')
                isel = c.find(NS + 'is')
                if t == 's' and v is not None:
                    val = ss[int(v.text)]
                elif t == 'inlineStr' and isel is not None:
                    val = ''.join(x.text or '' for x in isel.iter(NS + 't'))
                elif v is not None:
                    val = v.text
                else:
                    val = ''
                cells[col] = val
            rows.append(cells)
    return rows


def read_userdata(path):
    """读行为 CSV（xlsx 格式）UserData，返回 (ID, 实验时间, 实验次数)"""
    rows = read_sheet(path, 'UserData')
    if not rows:
        return None
    hdr, d_ = rows[0], rows[1] if len(rows) > 1 else {}
    def get(key):
        for col, h in hdr.items():
            if h and h.strip() == key:
                return d_.get(col)
        return None
    return (get('ID'), get('实验时间'), get('实验次数'))


def set_trial_number(path, new_trial):
    """修改 CSV 内部 UserData 的'实验次数'字段（第 2 行对应列）"""
    tmp = path + '.tmp'
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        ss = read_shared_strings(zin)
        tgt = sheet_target(zin, 'UserData')
        for item in zin.namelist():
            data = zin.read(item)
            if item == tgt:
                root = ET.fromstring(data)
                hdr_cols = {}
                for row in root.iter(NS + 'row'):
                    if row.get('r') == '1':
                        for c in row.findall(NS + 'c'):
                            col = ''.join(ch for ch in c.get('r', '') if ch.isalpha())
                            v = c.find(NS + 'v')
                            if v is not None and c.get('t') == 's':
                                hdr_cols[col] = ss[int(v.text)]
                        break
                trial_col = next((c for c, h in hdr_cols.items() if h == '实验次数'), None)
                if trial_col is None:
                    raise ValueError('未找到实验次数列')
                for row in root.iter(NS + 'row'):
                    if row.get('r') == '2':
                        for c in row.findall(NS + 'c'):
                            col = ''.join(ch for ch in c.get('r', '') if ch.isalpha())
                            if col == trial_col:
                                v = c.find(NS + 'v')
                                if v is None:
                                    v = ET.SubElement(c, NS + 'v')
                                v.text = str(new_trial)
                                c.set('t', '')
                        break
                data = ET.tostring(root, encoding='utf-8', xml_declaration=True)
            zout.writestr(item, data)
    import shutil
    shutil.move(tmp, path)


def bdf_start(path):
    """BDF 头部起始时间（分钟数），兼容两种日期格式"""
    with open(path, 'rb') as f:
        hdr = f.read(256)
    m = re.search(rb'(\d{2})\.(\d{2})\.(\d{2})(\d{2})\.(\d{2})\.(\d{2})', hdr)
    if m:
        try:
            return int(m.group(4)) * 60 + int(m.group(5))
        except ValueError:
            pass
    m2 = re.search(rb'Startdate\s+(\d{2})-([A-Z]{3})-(\d{4})', hdr)
    mt2 = re.search(rb'(\d{2}\.\d{2}\.\d{2})(\d{2}\.\d{2}\.\d{2})', hdr)
    if m2 and mt2:
        try:
            hh, mm, ss = (int(x) for x in mt2.group(2).decode().split('.'))
            return hh * 60 + mm
        except ValueError:
            pass
    return None


def bdf_marks(path):
    """BDF 注释通道 TAL 文本（99/100 标记检查）"""
    TAL_RE = re.compile(rb'\+(\d+\.?\d*)\x14([^\x14]*)\x14')
    with open(path, 'rb') as f:
        data = f.read()
    texts = [g.decode('ascii', 'ignore').strip()
             for g in (m.group(2) for m in TAL_RE.finditer(data)) if g.strip()]
    return texts


def csv_time(fname):
    """CSV 文件名时间（分钟数）"""
    m = re.search(r'T(\d{2})-(\d{2})', fname)
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def check_scs(xlsx_path, log_path=None):
    """SCS 检查：返回 (xlsx时间列表, log时间列表, 是否一致)"""
    import openpyxl
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    ws = wb[wb.sheetnames[0]]
    xl = [str(r[3])[11:16] for r in ws.iter_rows(min_row=2, values_only=True) if r[3]]
    wb.close()
    if log_path and os.path.exists(log_path):
        lg = [ln[12:17] for ln in open(log_path, encoding='utf-8', errors='replace').read().splitlines()
              if ln.startswith('[') and 'X=' in ln]
    else:
        lg = []
    return xl, lg, (xl == lg)


def check_emotion(xlsx_path):
    """情绪评价检查：返回 (填写sheet数, 空白sheet列表)"""
    import openpyxl
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    filled, empty = [], []
    for sn in wb.sheetnames:
        ws = wb[sn]
        scores = [r[2] for r in ws.iter_rows(min_row=6, values_only=True)
                  if len(r) > 2 and r[2] is not None]
        (filled if len(scores) == 20 else empty).append(sn)
    wb.close()
    return filled, empty


def unhide_sheets(xlsx_path):
    """将所有 sheet 设为可见（.xlsm 转换后隐藏 sheet 修复）"""
    import openpyxl
    wb = openpyxl.load_workbook(xlsx_path)
    for sn in wb.sheetnames:
        if wb[sn].sheet_state != 'visible':
            wb[sn].sheet_state = 'visible'
    wb.save(xlsx_path)
    wb.close()


def safe_move(src, dst):
    """移动文件，目标存在时加序号"""
    import os, shutil
    if os.path.exists(dst):
        base, ext = os.path.splitext(dst)
        i = 2
        while os.path.exists(f'{base} ({i}){ext}'):
            i += 1
        dst = f'{base} ({i}){ext}'
    shutil.move(src, dst)
    return dst
