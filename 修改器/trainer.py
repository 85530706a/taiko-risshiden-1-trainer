#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
太阁立志传1 (DOS 繁中版) 热修改器
-------------------------------------------------
原理：游戏用的 DOSBox-X 在 dosbox.conf 里开了 mcp_server=27651，
它会主动连到本机 127.0.0.1:27651 的“调试器服务”。本程序就是这个服务，
连上后用 DOSBox-X 调试器命令实时读写游戏内存：
  * 金钱 / 能力 / 技能 / 功绩 —— 直接改内存里的数值
  * 决斗、军团战 —— 在内存里给游戏代码打补丁（不改任何文件，退出游戏即失效）
不碰存档 SAVE.DAT，也不改 MAIN.EXE。

用法：python3 trainer.py   然后浏览器打开 http://127.0.0.1:27680
（或者直接双击同目录的「启动游戏+修改器.command」）
"""
import json, os, socket, struct, sys, threading, time, traceback, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
GAME_DIR = os.path.normpath(os.path.join(HERE, '..', '游戏文件'))
CONF_FILE = os.path.join(HERE, 'trainer_settings.json')
DBG_PORT = int(os.environ.get('TK_DBG_PORT', 27651))
WEB_PORT = int(os.environ.get('TK_WEB_PORT', 27680))

# ---------------------------------------------------------------- 游戏常量
# MAIN.EXE 段（相对装载段）
SEG_DATA = 0x5578          # DS
SEG_DUEL = 0x2B87          # 决斗 / 军团战 代码所在段
SEG_MAPLOOP = 0x1C70       # 地图主循环
SEG_ICONS = 0x0DFE         # 图标菜单
SEG_CMDS = 0x3B06          # 移动光标等
OFF_PLAYER_PTR = 0x6268    # DS:[6268] -> 主角武将记录
OFF_MONEY = 0x006A         # DS:[006A] 主角随身金钱 (u16, 上限 60000 = 6000贯)
OFF_HDR = 0x0042           # DS:[0042] 进度数据开始
HDR_CASTLE = 20002         # 城池数组相对进度数据的偏移
CASTLE_N, CASTLE_SZ = 123, 24
SAM_SZ = 71
# 武将记录字段偏移
F_ORG, F_TRUST = 0x28, 0x2B
F_FOREIGN, F_BIZ, F_CHARM, F_CONDUCT, F_SWORD = 0x33, 0x34, 0x35, 0x36, 0x37
F_SKILL, F_HP = 0x39, 0x3B

# 代码补丁：(名字, 段, 偏移, 原始字节, 补丁字节模板(用 CAVE 段/偏移填), 依赖的开关)
CAVE_PARAS = 0x10           # 256 字节
CAVE_NAME = b'TKTRAINR'


def build_cave(load=0x9E4):
    c = bytearray(0x100)
    c[0:4] = b'TKTR'

    def put(off, hexs):
        b = bytes.fromhex(hexs.replace(' ', ''))
        c[off:off + len(b)] = b
    # 0x10  决斗：玩家选招结果强制为 2（中间那格「拼死攻擊」），0xFF(未选) 不动
    put(0x10, '3cff 740a 2e803e040000 7402 b002 2ae4 8986dafe cb')
    # 0x30  决斗：命中判定。敌人挨打且开一击必杀 -> 必中；主角挨打且开无敌 -> 必落空
    put(0x30, '53 8b5eea 3b1e6862 5b 7411 2e803e050000 7412 '
              '55 8bec 83460203 5d cb '
              '2e803e060000 7401 cb '
              '3b46ec 7fe9 cb')
    # 0x60  决斗：伤害 = 敌人剩余体力（一击必杀）
    put(0x60, '53 8b5eea 3b1e6862 7413 2e803e050000 740b 50 8a473b 32e4 8986d0fe 58 '
              '5b 83bed0fe00 cb')
    # 0x90  军团战：部队减员函数(子部队, 兵数)。子部队[0]=属于哪一方。
    #       在军表 DS:C7F8（10 项×13 字节，+0=哪一方，+9=主将）里找主角所在的一方：
    #       同一方=我军 -> 不减员；另一方=敌军 -> 兵力清零；主角不在这场仗里/开关没开 -> 跳回原代码 2B87:1FEA
    put(0x90, '55 8bec 8b5e06 56 be01c8 b90a00 '
              '8b04 3b066862 7408 83c60d e2f3 5e eb26 '
              '8a44f7 5e 3a07 7411 '
              '2e803e070000 7416 c7470c0000 31c0 5d cb '
              '2e803e080000 7405 b80100 5d cb')
    c[0xD3:0xD8] = b'\xea\xea\x1f' + struct.pack('<H', load + SEG_DUEL)
    # cave:00D8 播结局：push 4 ; call far 4AF2:1EE6（游戏自己的"结束主程序并交给 END.EXE"，4 = 统一天下）
    c[0xD8:0xDF] = b'\x6a\x04\x9a\xe6\x1e' + struct.pack('<H', load + 0x4AF2)
    return bytes(c)


CAVE_CODE = build_cave()
CAVE_END = 0xE0             # 补丁代码只占 0x10..0xDF
# 开关在 cave 里的字节位置
CAVE_FLAGS = {'duel_center': 4, 'duel_kill': 5, 'duel_god': 6, 'army_kill': 7, 'army_god': 8}


def patch_list(cave_seg, load=0x9E4):
    s = struct.pack('<H', cave_seg)
    return [
        # 决斗选招结束后：sub ah,ah / mov [bp-126h],ax  -> call far cave:0010 / nop
        ('duel_center', SEG_DUEL, 0xBF2F, bytes.fromhex('2ae48986dafe'), b'\x9a\x10\x00' + s + b'\x90'),
        # 命中判定：cmp ax,[bp-14h] / jg  -> call far cave:0030
        ('duel_hit', SEG_DUEL, 0xC021, bytes.fromhex('3b46ec7f03'), b'\x9a\x30\x00' + s),
        # 伤害为 0 判定：cmp word [bp-130h],0 -> call far cave:0060
        ('duel_dmg', SEG_DUEL, 0xC0F5, bytes.fromhex('83bed0fe00'), b'\x9a\x60\x00' + s),
        # 部队减员函数入口 -> jmp far cave:0090
        ('army', SEG_DUEL, 0x1FE4, bytes.fromhex('558bec8b5e'), b'\xea\x90\x00' + s),
        # 地图主循环调用图标菜单处 -> call far cave:00E0（有瞬移请求时先让游戏重载野外地图）
        ('tp_hook', SEG_MAPLOOP, 0xB4E9, b'\x9a\x40\x39' + struct.pack('<H', load + SEG_ICONS),
         b'\x9a\xe0\x00' + s),
        # 移动光标调用处 -> call far cave:00E8
        ('tp_hook2', SEG_MAPLOOP, 0xB48D, b'\x9a\x7e\x6f' + struct.pack('<H', load + SEG_CMDS),
         b'\x9a\xe8\x00' + s),
        # 火烧比叡山的触发条件里要求"主角不是自己城的城主"（cmp [castle+9],0 / je 失败）。
        # 当上城主后这个事件永远不来，所以把 je 改成 nop
        ('hiei', 0, 0xBC7A, bytes.fromhex('807f09007404'), bytes.fromhex('807f09009090')),
        # 三方原：要求"清洲的武将至少 2 人在主角的城里"（主角在清洲当差时才成立，当城主后永远不成立）→ jg 改 jmp
        ('mikata1', 0, 0xBD0F, bytes.fromhex('837ef8017f03'), bytes.fromhex('837ef801eb03')),
        # 三方原、長篠：要求武田电脑刚好把德川定为进攻目标、德川刚好以武田为目标（随机的 AI 状态）→ 不检查
        ('mikata2', 0, 0xBD47, bytes.fromhex('807f1e11756b807f1f037565'), bytes.fromhex('807f1e119090807f1f039090')),
        ('nagashino', 0, 0xBE9B, bytes.fromhex('807f1e11757c807f1f0375768bf0807c1e04756e807f1f037568'),
         bytes.fromhex('807f1e119090807f1f0390908bf0807c1e049090807f1f039090')),
    ]


def tp_stub(load):
    """cave:00E0 / 00E8 两个入口（图标菜单、移动光标），共用 00F0：
    有瞬移请求(cave:0009)就先调用游戏自己的“回到野外并重载地图”例程 1C70:B2DA"""
    seg = lambda x: struct.pack('<H', load + x)
    return (b'\xe8\x0d\x00' + b'\xea\x40\x39' + seg(SEG_ICONS) +       # E0: call F0 ; jmp 0DFE:3940
            b'\xe8\x05\x00' + b'\xea\x7e\x6f' + seg(SEG_CMDS) +        # E8: call F0 ; jmp 3B06:6F7E
            bytes.fromhex('2ed02e0900 7305') + b'\x9a\xda\xb2' + seg(SEG_MAPLOOP) +  # F0: shr byte cs:[9],1 ; jnc ; call
            b'\xc3')


# ---------------------------------------------------------------- 游戏实况（只读）
OFF_DATE = 0x6296          # 当前日期：年(-1500) 月 日 时
OFF_MONTH_LEN = 0x895F     # 每月天数表（下标 1..12）
OFF_ORG_PTR = 0x626A       # 主角所属势力记录
OFF_GATES = 0xB35A         # 城镇入口表 20×8：野外地图块(u16) x y / 城内地图块(u16) x y
OFF_MAPTYPE = OFF_HDR + 9  # 1=野外 2=城镇
OFF_EVFLAGS = 0x005A       # 已完成主线事件（位）
OFF_DEAD_ORG = 0x005C      # 已灭亡大名（位）
OFF_CUR_EVENT = 0x0057
OFF_TASK = OFF_HDR + 12    # 主角任务：类型 目标 期限
HDR_ORG, ORG_N, ORG_SZ = 2204, 20, 33
HDR_SAM = 2890
OFF_CASTLE_FIX = 0x76D2    # 城堡固定数据 123×9：相邻城[4] 地图块(u16) x y 属性

TOWNS = ['新發田', '諏訪', '鐮倉', '小田原', '府中', '駿府', '岡崎', '稻葉山', '安土',
         '京', '大和', '難波', '界', '伊勢', '出雲', '倉敷', '嚴島']
TITLES = ['浪人', '步兵頭', '領兵', '監察', '奉行', '中老', '家老', '宿老', '大名']
AMITY = ['盟友', '親密', '良好', '普通', '敵視', '敵對', '交戰', '?']
TASKS = ['進貢', '脅迫', '和睦', '同盟', '謀略', '朝廷工作', '購入兵糧', '購入槍枝', '買馬', '茶器',
         '修建', '蒐集情報', '開發新田', '攻城', '暗殺', '攻略', '築城', '錄用', '賣米']
EVENTS = ['桶狹間會戰', '墨俁築城', '金崎殿後', '姊川會戰', '火燒比叡山', '三方原會戰',
          '長篠會戰', '安土築城', '(大名後事件)', '討伐毛利・本能寺之變']

_KOEI = None


def koei_text(b):
    """游戏内部双字节编码 -> 文字（对照表 KoeiCht.txt 在游戏目录里）"""
    global _KOEI
    if _KOEI is None:
        _KOEI = {}
        try:
            with open(os.path.join(GAME_DIR, 'KoeiCht.txt'), 'rb') as f:
                for line in f.read().split(b'\r\n'):
                    if b'\t' in line:
                        ch, code = line.split(b'\t', 1)
                        try:
                            _KOEI[int(code, 16)] = ch.decode('gbk')
                        except (ValueError, UnicodeDecodeError):
                            pass
        except OSError:
            pass
    out, i = [], 0
    while i < len(b) and b[i]:
        c = b[i]
        if c >= 0x80 and i + 1 < len(b):
            out.append(_KOEI.get((c << 8) | b[i + 1], '?'))
            i += 2
        else:
            out.append(chr(c) if 32 <= c < 127 else '')
            i += 1
    return ''.join(out)


def build_world(m):
    u16 = lambda o: struct.unpack_from('<H', m, o)[0]
    sam_off = lambda i: OFF_HDR + HDR_SAM + SAM_SZ * i
    sam = lambda i: m[sam_off(i):sam_off(i) + SAM_SZ]
    def sname(i):
        if not (0 <= i < 241):
            return '—'
        r = sam(i)
        return koei_text(r[0:7]) + koei_text(r[7:14])
    cvar = lambda i: m[0x4E64 + 24 * i:0x4E64 + 24 * i + 24]
    cname = lambda i: koei_text(cvar(i)[0:9])
    cfix = lambda i: m[OFF_CASTLE_FIX + 9 * i:OFF_CASTLE_FIX + 9 * i + 9]
    dead_org = lambda o: bool(m[OFF_DEAD_ORG + (o >> 3)] & (1 << (o & 7)))
    evflags = u16(OFF_EVFLAGS)

    pp = u16(OFF_PLAYER_PTR)
    pid = (pp - OFF_HDR - HDR_SAM) // SAM_SZ
    p = sam(pid)
    porg = p[F_ORG]
    bc = sam(1)[0x29]
    boss_castle = (cname(bc) + '城') if bc < 123 else '主公所在的城'
    y, mo, d, hr = m[OFF_DATE:OFF_DATE + 4]
    ttype, ttgt, tterm = m[OFF_TASK:OFF_TASK + 3]
    tstate = m[OFF_TASK + 6]
    ttype = 0xFF if ttype == 0xFF else (ttype & 0x1F)
    task = '无'
    task_detail = {}
    if ttype < len(TASKS):
        task = TASKS[ttype]
        org_tasks = (0, 1, 2, 3, 4, 11, 15)             # 对象是某个大名家
        castle_tasks = (10, 12, 13, 16)                 # 对象是某座城（修建、开发新田、攻城、筑城）
        tgt = ''
        if ttype in org_tasks and ttgt < ORG_N:
            tgt = sname(m[OFF_HDR + HDR_ORG + ORG_SZ * ttgt]) + '家'
        elif ttype in castle_tasks and ttgt < 123:
            tgt = cname(ttgt) + '城'
        elif ttype == 14 and ttgt < 241:
            tgt = sname(ttgt)
        status = '已完成，进%s复命' % boss_castle if tstate & 4 else ('已逾期' if tstate & 1 else '进行中')
        task_detail = {'任务': task, '对象': tgt or '—', '剩余天数': '%d 天' % tterm, '状态': status}
        dataw = u16(OFF_TASK + 4)
        if dataw:
            task_detail['任务资金/成绩'] = dataw
        if ttype == 12:
            d1 = m[OFF_TASK + 7]
            if d1 != 0xFF:
                task_detail['预计工期'] = '%d 天' % d1
        if tgt:
            task += '（' + tgt + '）'
        task += '，' + ('已完成，进%s复命' % boss_castle if tstate & 4 else '还剩 %d 天' % tterm)
    me = {
        '日期': '%d年%d月%d日' % (1500 + y, mo, d),
        '姓名': sname(pid),
        '身份': TITLES[p[0x2A]] if p[0x2A] < len(TITLES) else str(p[0x2A]),
        '功绩(信赖)': u16(pp + F_TRUST),
        '所在': '城镇内' if m[OFF_MAPTYPE] == 2 else '野外',
        '当前任务': task,
    }

    # 势力
    orgs = []
    castles_of = {}
    for i in range(123):
        castles_of.setdefault(cvar(i)[10], []).append(i)
    porg_rec = m[OFF_HDR + HDR_ORG + ORG_SZ * porg:][:ORG_SZ] if porg < ORG_N else None
    for o in range(ORG_N):
        rec = m[OFF_HDR + HDR_ORG + ORG_SZ * o:][:ORG_SZ]
        head = rec[0]
        # 灭亡过的家，编号可能被"宣告独立"的新家重新用掉，但游戏不会清掉灭亡标记
        if head >= 241 or (dead_org(o) and not castles_of.get(o)):
            continue
        cl = []
        for ci in castles_of.get(o, []):
            c = cvar(ci)
            cl.append({'idx': ci, '城': cname(ci), '城主': sname(c[9]), '兵力': u16(0x4E64 + 24 * ci + 19),
                       '军费': u16(0x4E64 + 24 * ci + 13), '军粮': u16(0x4E64 + 24 * ci + 15),
                       '防御': c[23], '士气': c[21]})
        rel = ''
        if porg_rec is not None and o != porg:
            v = porg_rec[1 + o]
            rel = AMITY[v & 7] + ('·同盟' if v & 0x10 else '')
        elif o == porg:
            rel = '本家'
        people = []
        for si in range(241):
            r = sam(si)
            if r[F_ORG] != o or r[0x44] & 0x80 or not (1 <= r[0x2A] <= 8):
                continue
            ci = r[0x29]
            people.append({'id': si, '名': sname(si), '身份': TITLES[r[0x2A]],
                           '城': cname(ci) if ci < 123 else '—',
                           '城主': ci < 123 and cvar(ci)[9] == si, '大名': si == head})
        orgs.append({'id': o, '大名': sname(head), '关系': rel, '城数': len(cl),
                     '总兵力': sum(c['兵力'] for c in cl), 'castles': cl, 'people': people})

    # 主线
    done = [EVENTS[i] for i in range(len(EVENTS)) if evflags & (1 << i)]
    cur = m[OFF_CUR_EVENT]
    nxt, checks = None, []

    def unavailable(i):
        r = sam(i)
        return bool(r[0x3A] & 2) or bool(r[0x44] & 0x80)
    sunomata_missed = not evflags & 2 and (dead_org(7) or cvar(0x2F)[10] != 0xFF or p[0x2A] > 5)
    # 游戏每天开始时才检查主线事件；那一刻手上有任务、任务做完没复命、或有会要开，就整天跳过
    tstate_now = m[OFF_TASK + 6]
    idle_check = ('手上没有任务、没有待复命、没有待开的会', not tstate_now & 0x8C,
                  '有任务在身时游戏不会触发任何主线事件。先交差，别接新任务，休息一两天' if tstate_now & 0x0C
                  else '先去开完会（%s）' % boss_castle)
    if not evflags & 2 and not sunomata_missed:
        nxt = '墨俁築城'
        imagawa = []
        for ci in castles_of.get(porg, []):
            for j in cfix(ci)[:4]:
                if j < 123 and cvar(j)[10] == 8:
                    imagawa.append('%s 旁边的 %s' % (cname(ci), cname(j)))
        nob = sam(1)
        checks = [
            ('你的身份在步兵頭～中老', 1 <= p[0x2A] <= 5, '现在是' + me['身份']),
            ('墨俣还是空地', cvar(0x2F)[10] == 0xFF, ''),
            ('斋藤家还没灭', not dead_org(7), '斋藤被灭的话这个事件就没了'),
            ('织田的城旁边没有今川的城', not imagawa,
             '要先拿下：' + '、'.join(sorted(set(x.split(' 旁边的 ')[1] for x in imagawa))) if imagawa else ''),
            ('蜂须贺正胜还是浪人', sam(231)[0x2A] == 0 and not unavailable(231), ''),
            ('信长、柴田胜家、前田利家都在', not any(unavailable(i) for i in (1, 27, 39)), ''),
            ('信长没有外出', nob[0x10:0x14] == nob[0x14:0x18], '信长出门打仗时不会开这个会'),
            idle_check,
        ]
    elif not evflags & 4:
        nxt = '金崎殿後' + ('（墨俣筑城已经错过/跳过）' if sunomata_missed else '')
        checks = [
            ('你的身份还没到家老', p[0x2A] < 6, '现在是' + me['身份']),
            ('大垣城归织田（美浓到手）', cvar(0x30)[10] == porg, '去打斋藤的大垣城'),
            ('金崎城还在朝仓手里', cvar(0x0C)[10] == 3, ''),
            ('朝仓、浅井都还在', not dead_org(3) and not dead_org(11), ''),
            ('织田和朝仓关系是敌视以上', porg_rec is not None and (porg_rec[1 + 3] & 7) >= 4, ''),
            idle_check,
        ]
    elif evflags & 8 and not evflags & 0x10:
        nxt = '火燒比叡山'
        nob = sam(1)
        checks = [
            ('阪本城或二條城归织田', cvar(0x54)[10] == porg or cvar(0x61)[10] == porg,
             '去打阪本城（离比叡山最近）'),
            ('比叡山还在本愿寺手里', cvar(0x63)[10] == 19, ''),
            ('本愿寺还在，和织田关系是敌视以上', not dead_org(19) and porg_rec is not None
             and (porg_rec[1 + 19] & 7) >= 4, ''),
            ('比叡山的僧兵头领还在山上', sam(129)[0x29] == 0x63 and not unavailable(129), ''),
            ('信长在、没有外出', not unavailable(1) and nob[0x10:0x14] == nob[0x14:0x18], '信长出门打仗时不会开这个会'),
            ('你是城主也没关系（修改器已去掉"不能是城主"这条限制）', True, ''),
            idle_check,
        ]
    elif evflags & 0x10 and not evflags & 0x40:
        nob = sam(1)
        tk = [i for i in range(123) if cvar(i)[10] == 4]
        if not evflags & 0x20:
            nxt = '三方原會戰'
            checks = [
                ('织田和德川是同盟', porg_rec is not None and porg_rec[1 + 17] & 0x30 == 0x10
                 and (porg_rec[1 + 17] & 7) <= 1, '德川要是盟友'),
                ('织田、上杉、武田、德川都还在', not any(dead_org(o) for o in (0, 1, 4, 17)), '别灭上杉、武田、德川'),
                ('武田信玄、德川家康、信长都在', not any(unavailable(i) for i in (5, 133, 1)), ''),
                ('（"武田要以德川为目标""清洲武将在你城里"两条修改器已去掉）', True, ''),
                idle_check,
            ]
        else:
            nxt = '長篠會戰'
            capgov = cvar(porg_rec[0x15])[0x11] if porg_rec is not None and porg_rec[0x15] < 123 else 0
            c1, c4 = sam(1)[0x29], sam(4)[0x29]
            n1 = sum(1 for i in range(241) if sam(i)[0x2A] != 8 and sam(i)[0x29] == c1)
            n4 = sum(1 for i in range(241) if sam(i)[0x2A] != 8 and sam(i)[0x29] == c4)
            checks = [
                ('武田至少还有 2 座城', len(tk) >= 2, '现在 %d 座' % len(tk)),
                ('信长的城里至少 4 名武将', n1 >= 4, '现在 %d 名' % n1),
                ('朝仓义景所在城里至少 4 名武将', n4 >= 4, '现在 %d 名；别灭朝仓' % n4),
                ('织田本城的数值够（≥20）', capgov >= 20, '现在 %d' % capgov),
                ('织田和德川是同盟', porg_rec is not None and porg_rec[1 + 17] & 0x30 == 0x10
                 and (porg_rec[1 + 17] & 7) <= 1, ''),
                ('织田、武田、德川都还在', not any(dead_org(o) for o in (0, 4, 17)), ''),
                ('武田胜赖(?)、德川家康、信长都在', not any(unavailable(i) for i in (81, 133, 1)), ''),
                idle_check,
            ]
    elif evflags & 4 and not evflags & 0x200:
        nxt = '之后的主线（姊川、比叡山、三方原、長篠、安土）会陆续自动发生；最后是討伐毛利・本能寺'
        ndead = sum(1 for o in range(ORG_N) if m[OFF_HDR + HDR_ORG + ORG_SZ * o] >= 241 or dead_org(o))
        govern = u16(OFF_HDR + HDR_ORG + ORG_SZ * porg + 25) if porg < ORG_N else 0
        if evflags & 0x80:
            nxt = '討伐毛利・本能寺之變'
        lords = {cvar(i)[9] for i in range(123) if cvar(i)[10] == porg and cvar(i)[9] < 241 and sam(cvar(i)[9])[0x2A] >= 6}
        checks = [
            ('本能寺：你是城主', any(cvar(i)[9] == pid for i in range(123)), '要先当上城主'),
            ('本能寺：织田有 3 位以上家老/宿老城主', len(lords) >= 3, '现在 %d 位' % len(lords)),
            ('本能寺：已灭亡大名 ≥3 家', ndead >= 3, '现在 %d 家' % ndead),
            ('本能寺：京都（二條城、勝龍寺城）归织田', cvar(0x61)[10] == porg and cvar(0x62)[10] == porg, ''),
            ('本能寺：织田国力 ≥1600', govern >= 1600, '现在 %d' % govern),
        ]
    warn = ''
    if nxt == '墨俁築城' and p[0x2A] == 5:
        warn = '⚠ 你已经是中老了，再升一级（家老）墨俣筑城就永远不会触发。先别抢太多任务，尽快拿下今川的边境城。'
    elif nxt == '金崎殿後' and p[0x2A] == 5:
        warn = '⚠ 你已经是中老了，升到家老金崎殿后就不会触发。'
    story = {'warn': warn, 'done': done, 'current': EVENTS[cur] if cur < len(EVENTS) else '',
             'next': nxt, 'checks': [{'text': a, 'ok': bool(b), 'note': c} for a, b, c in checks]}
    return {'me': me, 'task': task_detail, 'orgs': orgs, 'story': story}


DEFAULTS = {
    'money_on': True, 'money': 50000,
    'stats_on': True, 'skills_on': True, 'hp_on': True,
    'trust_on': False,
    'rank': 5, 'rank_lock': False,
    'castle_on': False,
    'duel_center': True, 'duel_kill': True, 'duel_god': True,
    'army_kill': True, 'army_god': True,
}


# ---------------------------------------------------------------- DOSBox 连接
class Link:
    def __init__(self):
        self.sock = None
        self.buf = b''
        self.rid = 0
        self.lock = threading.Lock()
        self.srv = socket.socket()
        self.srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.srv.bind(('127.0.0.1', DBG_PORT))
        self.srv.listen(1)
        threading.Thread(target=self._accept, daemon=True).start()

    def _accept(self):
        while True:
            c, _ = self.srv.accept()
            c.settimeout(10)
            with self.lock:
                try:
                    if self.sock:
                        self.sock.close()
                except OSError:
                    pass
                self.sock, self.buf = c, b''

    @property
    def connected(self):
        return self.sock is not None

    def _line(self):
        while b'\n' not in self.buf:
            d = self.sock.recv(1 << 20)
            if not d:
                raise OSError('closed')
            self.buf += d
        l, self.buf = self.buf.split(b'\n', 1)
        return l

    def ex(self, cmd):
        with self.lock:
            if not self.sock:
                raise OSError('DOSBox 未连接')
            try:
                self.rid += 1
                i = self.rid
                self.sock.sendall(('REQ %d EXEC %s\n' % (i, cmd)).encode())
                out = []
                while True:
                    l = self._line()
                    if l.startswith(b'BEGIN %d' % i):
                        continue
                    if l == b'END %d' % i:
                        break
                    out.append(l.decode('latin1'))
                return '\n'.join(out)
            except OSError:
                try:
                    self.sock.close()
                except OSError:
                    pass
                self.sock = None
                raise

    # ---- 内存
    def read(self, seg, off, n):
        fn = 'ZZ%04d.BIN' % (DBG_PORT % 10000)
        path = os.path.join(GAME_DIR, fn)
        self.ex('MEMDUMPBIN %X:%X %X %s' % (seg, off, n, fn))
        try:
            with open(path, 'rb') as f:
                d = f.read()
        finally:
            try:
                os.remove(path)
            except OSError:
                pass
        if len(d) != n:
            raise OSError('读内存失败')
        return d

    def write(self, seg, off, data):
        for i in range(0, len(data), 32):
            chunk = data[i:i + 32]
            self.ex('SM %X:%X %s' % (seg, off + i, ' '.join('%02X' % b for b in chunk)))


# ---------------------------------------------------------------- 修改逻辑
class Trainer:
    def __init__(self, link):
        self.link = link
        self.cfg = dict(DEFAULTS)
        try:
            with open(CONF_FILE, encoding='utf-8') as f:
                self.cfg.update(json.load(f))
        except (OSError, ValueError):
            pass
        self.status = {'state': '等待 DOSBox 连接…'}
        self.load = None
        self.cave = None
        self.lock = threading.Lock()
        self.pending_teleport = None
        self.last_teleport = None
        self.tp_target = None
        self.pending_skip = False
        self.pending_finish = False
        self.pending_report = False
        self.finish_msg = ''
        self.pending_rank = None
        self.pending_charge = False
        self.charge_msg = ''
        self.pending_defect = None
        self.defect_msg = ''
        self.pending_absorb = None
        self.ending_armed = False
        self.absorb_msg = ''
        self.skip_msg = ''
        self.world = {}

    def save_cfg(self):
        try:
            with open(CONF_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.cfg, f, ensure_ascii=False, indent=1)
        except OSError:
            pass

    # 找到 MAIN.EXE 的装载段
    def find_main(self):
        out = self.link.ex('DOS MCBS')
        psp = None
        for line in out.splitlines():
            p = line.split()
            if len(p) >= 4 and p[-1] == 'MAIN':
                try:
                    if int(p[0], 16) + 1 == int(p[2], 16):
                        psp = int(p[2], 16)
                except ValueError:
                    pass
        if psp is None:
            return None
        load = psp + 0x10
        # 校验代码特征
        for name, seg, off, orig, new in patch_list(0, psp + 0x10):
            cur = self.link.read(load + seg, off, len(orig))
            if cur != orig and cur != new and cur[:1] not in (b'\x9a', b'\xea'):
                return None
        return load

    def conv_mcbs(self):
        """常规内存里所有 MCB 的段地址（来自调试器 DOS MCBS 列表）"""
        segs = []
        for line in self.link.ex('DOS MCBS').splitlines():
            if line.strip().startswith('Upper memory'):
                break
            p = line.split()
            if len(p) >= 3 and p[1].isdigit():
                try:
                    segs.append(int(p[0], 16))
                except ValueError:
                    pass
        return segs

    # 在常规内存最后一个空闲块尾部划出 256 字节，挂一个归 DOS 所有的 MCB，放补丁代码
    def ensure_cave(self):
        L = self.link
        if self.cave:
            if L.read(self.cave, 0, 4) == b'TKTR':
                return self.cave
            self.cave = None
        free = None
        for seg in self.conv_mcbs():
            h = L.read(seg, 0, 16)
            typ, owner, size = h[0], struct.unpack_from('<H', h, 1)[0], struct.unpack_from('<H', h, 3)[0]
            if typ not in (0x4D, 0x5A):
                continue
            if h[8:16] == CAVE_NAME and L.read(seg + 1, 0, 4) == b'TKTR':
                self.cave = seg + 1
                return self.cave
            if owner == 0 and size > CAVE_PARAS + 0x40 and seg + 1 + size <= 0xA000:
                free = (seg, typ, size)
        if not free:
            raise RuntimeError('找不到空闲内存放补丁代码')
        fseg, ftyp, fsize = free
        newsize = fsize - (CAVE_PARAS + 1)
        mseg = fseg + 1 + newsize
        # 写新 MCB（类型沿用原块，所有者=0008 系统，名字 TKTRAINR）
        mcb = bytes([ftyp]) + struct.pack('<HH', 0x0008, CAVE_PARAS) + b'\0\0\0' + CAVE_NAME
        L.write(mseg + 1, 0, build_cave(self.load or 0x9E4))
        L.write(mseg, 0, mcb)
        L.write(fseg, 0, bytes([0x4D]) + struct.pack('<H', 0) + struct.pack('<H', newsize))
        self.cave = mseg + 1
        return self.cave

    def tick(self):
        L = self.link
        if not L.connected:
            self.status = {'state': '等待 DOSBox 连接…（请用「启动游戏+修改器」或先开修改器再开游戏）'}
            self.load = None
            self.cave = None
            return
        load = self.find_main()
        if load is None:
            self.status = {'state': '已连接 DOSBox，等待进入游戏（片头/标题画面）…'}
            self.load = None
            self.cave = None
            return
        if load != self.load:
            self.load, self.cave = load, None
        ds = load + SEG_DATA
        cfg = self.cfg
        cave = self.ensure_cave()
        # 开关字节
        flags = bytearray(L.read(cave, 0, 16))
        want = bytearray(flags)
        for k, pos in CAVE_FLAGS.items():
            want[pos] = 1 if cfg.get(k) else 0
        if want != flags:
            L.write(cave, 0, bytes(want[:16]))
        code = build_cave(load)[0x10:CAVE_END] + tp_stub(load)
        if L.read(cave, 0x10, len(code)) != code:
            L.write(cave, 0x10, code)
        # 代码补丁
        need = {'duel_center': cfg.get('duel_center'),
                'duel_hit': cfg.get('duel_kill') or cfg.get('duel_god'),
                'duel_dmg': cfg.get('duel_kill'),
                'army': cfg.get('army_kill') or cfg.get('army_god'),
                'tp_hook': True, 'tp_hook2': True, 'hiei': True,
                'mikata1': True, 'mikata2': True, 'nagashino': True}
        patched = {}
        for name, seg, off, orig, new in patch_list(cave, load):
            cur = L.read(load + seg, off, len(orig))
            if need[name]:
                if cur != new:
                    L.write(load + seg, off, new)
                patched[name] = True
            else:
                if cur != orig:
                    L.write(load + seg, off, orig)
                patched[name] = False
        # 播结局：每天开始时游戏会调用 0000:C932（主线事件调度）。把它开头改成 call cave:00D8，
        # 休息一天就进统一天下结局（cave:00D8 = push 4 ; call 游戏自己的结束例程，不返回）
        if self.ending_armed:
            want_end = b'\x9a\xd8\x00' + struct.pack('<H', cave)
            if L.read(load, 0xC932, 5) != want_end:
                L.write(load, 0xC932, want_end)
        # 数值
        pp = struct.unpack('<H', L.read(ds, OFF_PLAYER_PTR, 2))[0]
        ok_player = OFF_HDR + 2890 <= pp < OFF_HDR + 2890 + 241 * SAM_SZ and (pp - OFF_HDR - 2890) % SAM_SZ == 0
        info = {}
        if ok_player:
            rec = bytearray(L.read(ds, pp, SAM_SZ))
            new = bytearray(rec)
            if cfg.get('stats_on'):
                for f in (F_FOREIGN, F_BIZ, F_CHARM, F_CONDUCT, F_SWORD):
                    new[f] = max(new[f], 100)
            if cfg.get('skills_on'):
                sk = struct.unpack_from('<H', new, F_SKILL)[0]
                sk |= 0x00FF | 0xFC00   # 辩才/筑城/骑马/铁炮/艺术/茶道/谋略 全部 3 级
                struct.pack_into('<H', new, F_SKILL, sk)
            if cfg.get('hp_on'):
                new[F_HP] = max(new[F_HP], 100)
            if cfg.get('trust_on'):
                struct.pack_into('<H', new, F_TRUST, 10000)
            # 职位：1 步兵頭 … 7 宿老
            if self.pending_rank is not None:
                if 1 <= self.pending_rank <= 7:
                    new[0x2A] = self.pending_rank
                self.pending_rank = None
            elif cfg.get('rank_lock') and 1 <= int(cfg.get('rank', 0)) <= 7 and 1 <= new[0x2A] <= 7:
                new[0x2A] = int(cfg['rank'])
            if new != rec:
                # 只写改动的那一段
                a = next(i for i in range(SAM_SZ) if new[i] != rec[i])
                b = max(i for i in range(SAM_SZ) if new[i] != rec[i]) + 1
                L.write(ds, pp + a, bytes(new[a:b]))
                rec = new
            info = {
                '外交': rec[F_FOREIGN], '内政': rec[F_BIZ], '魅力': rec[F_CHARM],
                '统御': rec[F_CONDUCT], '武力': rec[F_SWORD], '体力': rec[F_HP],
                '功绩(信赖)': struct.unpack_from('<H', rec, F_TRUST)[0],
                '技能码': '%04X' % struct.unpack_from('<H', rec, F_SKILL)[0],
            }
            org = rec[F_ORG]
            if cfg.get('castle_on'):
                base = OFF_HDR + HDR_CASTLE
                blob = bytearray(L.read(ds, base, CASTLE_N * CASTLE_SZ))
                n = 0
                for i in range(CASTLE_N):
                    o = i * CASTLE_SZ
                    if blob[o + 10] == org:
                        n += 1
                        m = struct.unpack_from('<H', blob, o + 13)[0]
                        fd = struct.unpack_from('<H', blob, o + 15)[0]
                        if m < 30000 or fd < 30000:
                            struct.pack_into('<H', blob, o + 13, max(m, 30000))
                            struct.pack_into('<H', blob, o + 15, max(fd, 30000))
                            L.write(ds, base + o + 13, bytes(blob[o + 13:o + 17]))
                info['己方城池数'] = n
        if cfg.get('money_on'):
            v = max(0, min(60000, int(cfg.get('money', 50000))))
            cur = struct.unpack('<H', L.read(ds, OFF_MONEY, 2))[0]
            if cur != v:
                L.write(ds, OFF_MONEY, struct.pack('<H', v))
        # 瞬移请求：('town', i) 到城镇入口 / ('castle', i) 到城堡
        if self.pending_teleport is not None:
            kind, t = self.pending_teleport
            self.pending_teleport = None
            pos = None
            if ok_player and kind == 'town' and 0 <= t < len(TOWNS):
                pos = L.read(ds, OFF_GATES + 8 * t, 4)       # 城镇入口在野外地图上的位置
                label = TOWNS[t] + '（城镇入口）'
            elif ok_player and kind == 'castle' and 0 <= t < 123:
                pos = L.read(ds, OFF_CASTLE_FIX + 9 * t + 4, 4)
                label = koei_text(L.read(ds, 0x4E64 + 24 * t, 9)) + '城'
            if pos:
                mp, x, y = struct.unpack('<HBB', pos)
                # 游戏自己的“回到野外”例程会把主角放到 [5F36]/[5F38]/[5F3A]+1
                L.write(ds, 0x5F36, struct.pack('<HHH', mp, x, (y - 1) & 0xFF))
                L.write(ds, pp + 0x10, pos * 3)                # 当前 / 出发 / 目的 位置
                L.write(ds, pp + 0x1C, b'\x14')
                L.write(ds, pp + 0x22, b'\x14')
                L.write(cave, 9, b'\x01')                     # 通知钩子：下次回到地图时重载画面
                self.last_teleport = label
                self.tp_target = pos
        elif ok_player and (self.tp_target is None or L.read(ds, pp + 0x10, 4) != self.tp_target):
            # 主角已经自己走开了（或修改器重启过），取消还没用掉的重载请求，免得之后被拉回去
            if L.read(cave, 9, 1) != b'\x00':
                L.write(cave, 9, b'\x00')
            self.tp_target = None
        # 跳到月底：把日期改成本月最后一天，再睡一天就是下月 1 号（评定会议）
        if self.pending_skip:
            self.pending_skip = False
            ttype = L.read(ds, OFF_TASK, 1)[0]
            y, mo, d = L.read(ds, OFF_DATE, 3)
            mlen = L.read(ds, OFF_MONTH_LEN + mo, 1)[0] if 1 <= mo <= 12 else 0
            tst = L.read(ds, OFF_TASK + 6, 1)[0]
            if ttype != 0xFF and (ttype & 0x1F) < len(TASKS) and not tst & 4:
                self.skip_msg = '你手上还有任务「%s」没做完，先做完（或按「一键完成」）再跳。' % TASKS[ttype & 0x1F]
            elif not (28 <= mlen <= 31):
                self.skip_msg = '读不到月份长度，没有跳。'
            elif d >= mlen:
                self.skip_msg = '已经是月底了，去游戏里睡一天就到 %d 月 1 日。' % (mo % 12 + 1)
            else:
                L.write(ds, OFF_DATE + 2, bytes([mlen]))
                self.skip_msg = '已跳到 %d月%d日。去游戏里休息一天，就到 %d 月 1 日评定会议。' % (mo, mlen, mo % 12 + 1)
        # 直接交差：照游戏复命后的做法清空任务（1C70:2ED8），不用找信长
        if self.pending_report:
            self.pending_report = False
            hdr = bytearray(L.read(ds, OFF_TASK, 9))
            if hdr[0] == 0xFF:
                self.finish_msg = '你现在没有任务，不用交差。'
            else:
                name = TASKS[hdr[0] & 0x1F] if (hdr[0] & 0x1F) < len(TASKS) else '任务'
                hdr[0] = hdr[1] = hdr[2] = 0xFF
                hdr[4] = hdr[5] = 0
                hdr[6] &= 0x80
                hdr[7] = 0
                hdr[8] = 0xFF
                L.write(ds, OFF_TASK, bytes(hdr))
                self.finish_msg = '「%s」已交差，手上清空了。不用去找信长。' % name
        # 一键完成当前任务：标记“已完成”，清掉“逾期/失败”，成绩不为 0
        if self.pending_finish:
            self.pending_finish = False
            hdr = bytearray(L.read(ds, OFF_TASK, 9))     # 类型 目标 期限 ? 成绩(u16) 状态 数据1 数据2
            t = hdr[0]
            if t == 0xFF or (t & 0x1F) >= len(TASKS):
                self.finish_msg = '你现在没有任务。'
            else:
                val = struct.unpack_from('<H', hdr, 4)[0] & 0x7FFF
                if val == 0:
                    val = 1000
                struct.pack_into('<H', hdr, 4, val)             # 清失败位
                hdr[6] = (hdr[6] & 0xC0 & ~0x01) | 0x04         # 完成=1，生效/逾期/休假/缺席=0
                hdr[0] = t & 0x7F                               # 清“中止”
                hdr[2] = max(hdr[2], 30)                        # 期限留足
                L.write(ds, OFF_TASK, bytes(hdr[:7]))
                self.finish_msg = '「%s」已完成。去信长所在的城（面板「实况」里有写，瞬移→门的图标进城）复命就行，不用等开会。' % TASKS[t & 0x1F]
        # 军团战：我的部队直接冲到敌人面前（无视地形）
        if self.pending_absorb is not None:
            oid, self.pending_absorb = self.pending_absorb, None
            self.absorb_msg = self.do_absorb(ds, pp, oid) if ok_player else '读不到主角。'
        if self.pending_defect is not None:
            sid, self.pending_defect = self.pending_defect, None
            self.defect_msg = self.do_defect(ds, pp, sid) if ok_player else '读不到主角。'
        if self.pending_charge:
            self.pending_charge = False
            self.charge_msg = self.do_charge(ds, pp) if ok_player else '读不到主角。'
        snap = L.read(ds, 0, 0x10000)
        try:
            self.world = build_world(snap)
        except Exception as e:  # noqa
            self.world = {'error': '读取游戏数据失败：%s' % e}
        money = struct.unpack_from('<H', snap, OFF_MONEY)[0]
        self.status = {
            'state': '修改器运行中 ✔',
            'money': '%d 贯 %d 文' % (money // 10, (money % 10) * 100),
            'player': info,
            'patched': patched,
            'load': '%04X' % load, 'cave': '%04X' % cave,
        }

    def do_defect(self, ds, pp, sid):
        """策反必定成功：武将改投本家；他是城主的话城也一起过来，同城的敌将退回本国居城"""
        L = self.link
        SB, CV, FIX = OFF_HDR + HDR_SAM, 0x4E64, OFF_CASTLE_FIX
        if not 0 <= sid < 241:
            return '武将编号不对。'
        me = L.read(ds, pp, SAM_SZ)
        porg = me[F_ORG]
        r = bytearray(L.read(ds, SB + SAM_SZ * sid, SAM_SZ))
        name = koei_text(r[0:7]) + koei_text(r[7:14])
        old = r[F_ORG]
        if old == porg:
            return '%s 已经是自己人了。' % name
        if old >= ORG_N:
            return '%s 是浪人，用「录用」就行，不用策反。' % name
        org = L.read(ds, OFF_HDR + HDR_ORG + ORG_SZ * old, ORG_SZ)
        if org[0] == sid:
            return '%s 是这一家的大名，不能策反。' % name
        ci = r[0x29]
        lord = ci < 123 and L.read(ds, CV + 24 * ci + 9, 1)[0] == sid
        got_castle = ''
        if lord and L.read(ds, CV + 24 * ci + 10, 1)[0] == old:
            # 城跟着过来；同城的其他敌将退回本国居城
            cap = org[21]
            cap_pos = L.read(ds, FIX + 9 * cap + 4, 4) if cap < 123 else None
            allr = L.read(ds, SB, SAM_SZ * 241)
            for j in range(241):
                rj = allr[SAM_SZ * j:SAM_SZ * (j + 1)]
                if j != sid and rj[F_ORG] == old and rj[0x29] == ci and cap_pos:
                    L.write(ds, SB + SAM_SZ * j + 0x29, bytes([cap]))
                    L.write(ds, SB + SAM_SZ * j + 0x10, cap_pos * 3)
            L.write(ds, CV + 24 * ci + 10, bytes([porg]))
            got_castle = '，%s城也一起归了本家' % koei_text(L.read(ds, CV + 24 * ci, 9))
        else:
            # 不是城主：调到主角所在的城
            home = me[0x29]
            r[0x29] = home
            if home < 123:
                r[0x10:0x1C] = L.read(ds, FIX + 9 * home + 4, 4) * 3
        r[F_ORG] = porg
        L.write(ds, SB + SAM_SZ * sid + 0x10, bytes(r[0x10:0x2A]))
        # 手上的谋略任务算成功
        hdr = bytearray(L.read(ds, OFF_TASK, 7))
        task_note = ''
        if hdr[0] != 0xFF and hdr[0] & 0x1F == 4 and not hdr[6] & 4:
            val = struct.unpack_from('<H', hdr, 4)[0] & 0x7FFF or 1000
            struct.pack_into('<H', hdr, 4, val)
            hdr[6] = (hdr[6] & 0xC0) | 0x04
            hdr[2] = max(hdr[2], 30)
            L.write(ds, OFF_TASK, bytes(hdr))
            task_note = '。谋略任务已算成功，去信长所在的城复命'
        return '策反成功：%s 投靠了本家%s%s。' % (name, got_castle, task_note)

    def do_absorb(self, ds, pp, T):
        """整家投降：照游戏自己的"降伏"例程 1C70:95E8 + 灭家例程 2B87:815B 逐步改内存"""
        L = self.link
        SB, CV = OFF_HDR + HDR_SAM, 0x4E64
        OB = OFF_HDR + HDR_ORG
        me = L.read(ds, pp, SAM_SZ)
        A = me[F_ORG]
        if not (0 <= T < ORG_N) or T == A:
            return '这一家不能选。'
        orgs = bytearray(L.read(ds, OB, ORG_SZ * ORG_N))
        trec = orgs[ORG_SZ * T:ORG_SZ * (T + 1)]
        if trec[0] >= 241:
            return '这一家已经没了。'
        head_a = orgs[ORG_SZ * A]
        cap = trec[0x15]
        tname = koei_text(L.read(ds, SB + SAM_SZ * trec[0], 7)) + koei_text(L.read(ds, SB + SAM_SZ * trec[0] + 7, 7))
        sams = bytearray(L.read(ds, SB, SAM_SZ * 241))
        cvs = bytearray(L.read(ds, CV, 24 * 123))
        S = lambda i: sams[SAM_SZ * i:SAM_SZ * (i + 1)]
        # 1) 正在对这一家用兵/办事的武将召回（2B87:821E）
        ORG_T, CAS_T, SAM_T = {2, 3, 4, 7, 15}, {9, 10, 16, 25, 26, 28}, {17, 22, 23, 30, 31}
        for i in range(241):
            o = SAM_SZ * i
            act, tg = sams[o + 0x3D], sams[o + 0x3E]
            hit = (act in ORG_T and tg == T) or (act in CAS_T and tg < 123 and cvs[24 * tg + 10] == T) or \
                  (act in SAM_T and tg < 241 and sams[SAM_SZ * tg + F_ORG] == T)
            if not hit:
                continue
            if sams[o + 0x2A] == 0:
                continue
            sams[o + 0x3D] |= 0x80 | 0x40
            sams[o + 0x22] = sams[o + 0x1C] = 0x14
            sams[o + 0x18:o + 0x1C] = sams[o + 0x14:o + 0x18]
        # 2) 手上"攻略这一家"的任务算完成（2B87:82FF）
        hdr = bytearray(L.read(ds, OFF_TASK, 7))
        note = ''
        if hdr[0] != 0xFF and hdr[0] & 0x1F == 15 and hdr[1] == T:
            if struct.unpack_from('<H', hdr, 4)[0] == 0:
                struct.pack_into('<H', hdr, 4, 1000)
            hdr[6] |= 4
            L.write(ds, OFF_TASK, bytes(hdr))
            note = '，手上的攻略任务也算完成了'
        # 3) 这一家的武将全部归本家，以原居城为家，身份降两级（1C70:9675）
        cfix = L.read(ds, OFF_CASTLE_FIX + 9 * cap + 4, 4) if cap < 123 else None
        n_sam = 0
        for i in range(1, 241):
            o = SAM_SZ * i
            if sams[o + F_ORG] != T:
                continue
            sams[o + F_ORG] = A
            if cap < 123:
                sams[o + 0x29] = cap
                sams[o + 0x14:o + 0x18] = cfix
                sams[o + 0x18:o + 0x1C] = cfix
            sams[o + 0x22] = sams[o + 0x1C] = 0x14
            r = sams[o + 0x2A]
            r = 1 if r <= 2 else r - 2
            sams[o + 0x2A] = r
            struct.pack_into('<H', sams, o + 0x2B, (0x28 << r) & 0xFFFF)
            sams[o + 0x44] &= 0x0F
            sams[o + 0x3D] = 0x15
            n_sam += 1
        # 4) 城全部归本家：居城保留原大名当城主，其余城主改成本家大名（1C70:96F0）
        n_cas = 0
        for ci in range(123):
            o = 24 * ci
            if cvs[o + 10] != T:
                continue
            cvs[o + 10] = A
            cvs[o + 22] |= 0x20
            if cvs[o + 22] & 0x80:
                cvs[o + 22] &= 0x5F
            else:
                cvs[o + 9] = head_a
            n_cas += 1
        old_s = L.read(ds, SB, SAM_SZ * 241)
        old_c = L.read(ds, CV, 24 * 123)
        for i in range(241):                       # 只写改过的记录
            o = SAM_SZ * i
            if sams[o:o + SAM_SZ] != old_s[o:o + SAM_SZ]:
                L.write(ds, SB + o, bytes(sams[o:o + SAM_SZ]))
        for i in range(123):
            o = 24 * i
            if cvs[o:o + 24] != old_c[o:o + 24]:
                L.write(ds, CV + o, bytes(cvs[o:o + 24]))
        # 5) 灭家（2B87:815B）：标记灭亡、清关系、清各家以它为目标的进攻状态
        orgs[ORG_SZ * T] = 0xFF
        for o in range(ORG_N):
            v = 0 if o == T else 3
            orgs[ORG_SZ * o + 1 + T] = v
            orgs[ORG_SZ * T + 1 + o] = v
            if orgs[ORG_SZ * o + 0x1E] == T:
                orgs[ORG_SZ * o + 0x1F] = 0
        L.write(ds, OB, bytes(orgs))   # 20×33 字节，不大
        dead = L.read(ds, OFF_DEAD_ORG + (T >> 3), 1)[0] | (1 << (T & 7))
        L.write(ds, OFF_DEAD_ORG + (T >> 3), bytes([dead]))
        tb = bytearray(L.read(ds, 0x776, 12 * 30))
        for k in range(30):
            if tb[12 * k + 9] == T:
                tb[12 * k + 9] = 0xFF
                tb[12 * k + 0xB] &= 0xFE
        L.write(ds, 0x776, bytes(tb))
        return '%s家整家投降：%d 座城、%d 名武将归了本家%s。回游戏走一步，地图就会刷新。' % (tname, n_cas, n_sam, note)

    def do_charge(self, ds, pp):
        L = self.link
        ARMY, SUB, GRID, W = 0xC7F8, 0xCC56, 0xC998, 18
        armies = L.read(ds, ARMY, 13 * 10)
        mine = None
        for k in range(10):
            if struct.unpack_from('<H', armies, 13 * k + 9)[0] == pp:
                mine = (armies[13 * k], armies[13 * k + 1])
        if mine is None:
            return '现在不在战场上（或者你没有带兵参战）。在会战地图上再按。'
        side = mine[0]
        subs = L.read(ds, SUB, 20 * 30)
        rows = (SUB - GRID) // (2 * W)
        grid = bytearray(L.read(ds, GRID, 2 * W * rows))
        g = lambda x, y: struct.unpack_from('<H', grid, 2 * (y * W + x))[0]

        def unit(i):
            r = subs[20 * i:20 * i + 20]
            return {'ptr': SUB + 20 * i, 'side': r[0], 'army': r[1], 'x': r[5], 'y': r[6],
                    'men': struct.unpack_from('<H', r, 0xC)[0]}
        units = [unit(i) for i in range(30)]
        onmap = lambda u: 0 <= u['x'] < W and 0 <= u['y'] < rows and g(u['x'], u['y']) == u['ptr']
        enemies = [u for u in units if u['side'] != side and u['men'] > 0 and onmap(u)]
        movers = [u for u in units if u['side'] == side and (u['side'], u['army']) == mine and u['men'] > 0 and onmap(u)]
        if not enemies:
            return '地图上找不到还有兵的敌军部队。'
        if not movers:
            return '你的部队现在不在地图上（可能已撤退或兵力为 0）。'
        target = max(enemies, key=lambda u: u['men'])
        moved = 0
        for u in movers:
            spot = None
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                x, y = target['x'] + dx, target['y'] + dy
                if 0 <= x < W and 0 <= y < rows and g(x, y) == 0:
                    spot = (x, y)
                    break
            if spot is None:
                break
            struct.pack_into('<H', grid, 2 * (u['y'] * W + u['x']), 0)
            struct.pack_into('<H', grid, 2 * (spot[1] * W + spot[0]), u['ptr'])
            L.write(ds, GRID + 2 * (u['y'] * W + u['x']), b'\0\0')
            L.write(ds, GRID + 2 * (spot[1] * W + spot[0]), struct.pack('<H', u['ptr']))
            L.write(ds, u['ptr'] + 5, bytes(spot))
            moved += 1
        if not moved:
            return '敌军旁边已经没有空位了。'
        return '已把你的 %d 支部队移到敌军（%d 兵）旁边。画面在下一次行动后刷新，直接下「攻擊」指令就行。' % (moved, target['men'])

    def loop(self):
        while True:
            try:
                with self.lock:
                    self.tick()
            except Exception as e:  # noqa
                self.status = dict(self.status, error=str(e))
                if os.environ.get('TK_DEBUG'):
                    traceback.print_exc()
            time.sleep(0.7)


# ---------------------------------------------------------------- 网页界面
PAGE = r'''<!doctype html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>太阁立志传1 修改器</title>
<style>
:root{--bg:#f6f1e7;--card:#fffdf8;--ink:#2b2420;--muted:#7a6e63;--acc:#a23b2a;--line:#e3d8c6}
@media (prefers-color-scheme:dark){:root{--bg:#1c1917;--card:#26221f;--ink:#efe7dc;--muted:#a89c8f;--acc:#e0705c;--line:#3a332d}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,"PingFang TC","PingFang SC",sans-serif}
main{max-width:760px;margin:0 auto;padding:20px 16px 40px}
h1{font-size:22px;margin:0 0 4px}.sub{color:var(--muted);margin:0 0 16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin:12px 0}
.card h2{font-size:16px;margin:0 0 8px;color:var(--acc)}
label.row{display:flex;gap:10px;align-items:flex-start;padding:6px 0;cursor:pointer}
label.row input{margin-top:4px;width:18px;height:18px;accent-color:var(--acc)}
.row small{display:block;color:var(--muted)}
#st{font-weight:600}.err{color:var(--acc)}
.kv{display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:6px;margin-top:8px}
.kv div{background:var(--bg);border-radius:8px;padding:4px 8px;font-size:13px}
.hint{color:var(--muted);font-size:13px;margin:4px 0}
.row2{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
select,button{font:inherit;padding:5px 10px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink)}
button{background:var(--acc);color:#fff;border:none;cursor:pointer}
.ck{padding:3px 0}.ok{color:#3c8a4a}.no{color:var(--acc)}
.tb{width:100%;border-collapse:collapse;font-size:13px}.tb td,.tb th{padding:5px 6px;border-bottom:1px solid var(--line);text-align:left}
.tb tr.org{cursor:pointer}.tb tr.org:hover{background:var(--bg)}.tb tr.sub td{background:var(--bg);font-size:12px}
.tbw{overflow-x:auto}
#tpq{width:100%;font:inherit;padding:7px 10px;margin:6px 0;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink)}
#dfq{width:100%;font:inherit;padding:7px 10px;margin:6px 0;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink)}
#dfres{display:flex;flex-direction:column;gap:4px;margin-bottom:8px}
#dfres button{display:flex;justify-content:space-between;gap:8px;text-align:left;background:var(--bg);color:var(--ink);border:1px solid var(--line)}
#dfres button:hover{border-color:var(--acc)}#dfres small{color:var(--muted)}
#tpres{display:flex;flex-direction:column;gap:4px;margin-bottom:8px}
#tpres button{display:flex;justify-content:space-between;gap:8px;text-align:left;background:var(--bg);color:var(--ink);border:1px solid var(--line)}
#tpres button:hover{border-color:var(--acc)}#tpres small{color:var(--muted)}
input[type=number]{width:110px;padding:4px 6px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink)}
</style></head><body><main>
<h1>太阁立志传1 热修改器</h1>
<p class="sub">游戏运行中实时生效，不改存档、不改游戏文件。勾选即生效，设置会自动记住。</p>
<div class="card"><div id="st">…</div><div id="err" class="err"></div><div class="kv" id="me"></div><div class="kv" id="kv"></div>
<div class="row2" style="margin-top:10px"><button id="skip">⏩ 跳到月底</button><span class="hint">再在游戏里休息一天，就是下个月 1 号评定会议。手上有任务时不能用。</span></div>
<div id="skipmsg" class="hint"></div>
<div class="row2" style="margin-top:6px"><button id="finish">✅ 一键完成当前任务</button><span class="hint">任务直接算完成，不会失败、不会逾期。然后进信长所在的城复命（随时都行，安土筑城后是安土城）。</span></div>
<div class="row2" style="margin-top:6px"><button id="report">📮 直接交差</button><span class="hint">不用去找信长，任务直接从手上清掉（相当于已经复命）。找不到信长、或者懒得跑的时候用。</span></div>
<div id="finishmsg" class="hint"></div></div>

<div class="card"><h2>🎖 职位</h2>
<div class="row2"><select id="rank"><option value="1">步兵頭</option><option value="2">領兵</option><option value="3">監察</option><option value="4">奉行</option><option value="5">中老</option><option value="6">家老</option><option value="7">宿老</option></select><button id="setrank">改职位</button></div>
<label class="row"><input type="checkbox" data-k="rank_lock"><span>锁定在上面选的职位<small>游戏想给你升官、降职都不会生效。墨俣筑城要求中老及以下，金崎殿后要求家老以下，想等这两个事件就锁在中老。</small></span></label>
<p class="hint">「城主」不是职位，是信长另外任命的，这里改不了。大名要等本能寺之后，这里也不提供。</p>
</div>

<div class="card"><h2>📜 主线进度（实时）</h2>
<div id="story">…</div></div>

<div class="card"><h2>🏃 瞬移</h2>
<p class="hint">在游戏的地图画面用（不要在对话、会议、战斗中）。地图画面有时不会马上刷新，没关系，按下面的方法进去就行。</p>
<input id="tpq" type="search" placeholder="搜索：城名、城镇、城主或大名（简体繁体都行，如 清洲、冈崎、织田）">
<div id="tpres"></div>
<div class="row2"><b>城堡</b><select id="castle"></select><button data-kind="castle">瞬移到城堡</button></div>
<p class="hint">瞬移后在游戏里点<b>门的图标（進入，右数第二个）</b>，出现城名后按 Enter 就进城堡（复命、开会都在这里）。</p>
<div class="row2"><b>城镇</b><select id="town"></select><button data-kind="town">瞬移到城镇</button></div>
<p class="hint">瞬移后在游戏里点「移動」（田字图标），在城镇列表里选<b>同一个城镇</b>，会立刻进城。</p>
<div id="tpmsg" class="hint"></div>
</div>

<div class="card"><h2>🤝 策反（必定成功）</h2>
<p class="hint">搜敌方武将，点一下就投靠本家。他是城主的话，城和城里的兵一起过来，同城的其他敌将退回他们的本国居城。手上有谋略任务的话，任务直接算成功。大名本人不能策反。</p>
<input id="dfq" type="search" placeholder="搜索武将、城名或大名家（简体繁体都行，如 大泽、鹈沼、斋藤）">
<div id="dfres"></div>
<div id="defectmsg" class="hint"></div>
</div>

<div class="card"><h2>🗾 各方势力（实时）</h2>
<p class="hint">点一行展开看这家的城堡。展开后有「🏳 整家投降」：这一家所有的城和武将直接归本家（照游戏自己的投降规则：武将身份降两级，原大名留在居城当城主）。<b>主线还要用到的家别点</b>：本能寺之前别动毛利。</p>
<div class="row2"><button id="ending">🏁 播放统一天下结局</button><span class="hint">全国只剩你一家时才能用。游戏只在打完仗或有人投降后才检查统一，整家投降收完后用这个按钮进结局。按之前先存档。</span></div>
<div id="absorbmsg" class="hint"></div>
<div class="tbw"><table class="tb" id="orgs"></table></div></div>

<div class="card"><h2>⚔ 个人决斗（野外遇敌、刺客等）</h2>
<label class="row"><input type="checkbox" data-k="duel_center"><span>抽签必中中间<small>每回合你的招式都停在正中间的「拼死攻擊」（伤害最高的一招）。</small></span></label>
<label class="row"><input type="checkbox" data-k="duel_kill"><span>一击必杀<small>你出手必中，一刀把对方体力砍到 0。</small></span></label>
<label class="row"><input type="checkbox" data-k="duel_god"><span>无敌<small>对方的攻击全部落空。</small></span></label>
</div>

<div class="card"><h2>🏯 军团战（野战 / 会战）</h2>
<label class="row"><input type="checkbox" data-k="army_kill"><span>敌军一击全灭<small>敌方部队只要一交战就兵力归零（友军被敌人打到也会这样，影响不大）。</small></span></label>
<label class="row"><input type="checkbox" data-k="army_god"><span>我军不减员<small>己方（同一势力）部队交战不掉兵。</small></span></label>
<div class="row2"><button id="charge">⚡ 我的部队冲到敌人面前</button><span class="hint">在会战地图上用：把你带的部队直接放到兵最多的敌军旁边，无视地形和路障，然后下「攻擊」。</span></div>
<div id="chargemsg" class="hint"></div>
</div>

<div class="card"><h2>💰 金钱与能力</h2>
<label class="row"><input type="checkbox" data-k="money_on"><span>锁定随身金钱 <input type="number" id="money" min="0" max="60000" step="100">
<small>这里填的是游戏内部数值：10 = 1 贯。默认 50000 = 5000 贯（上限 60000 = 6000 贯；超过 6000 贯商人不收货，所以留点余量）。</small></span></label>
<label class="row"><input type="checkbox" data-k="stats_on"><span>能力全满<small>外交、内政、魅力、统御、武力 = 100。</small></span></label>
<label class="row"><input type="checkbox" data-k="skills_on"><span>技能全满<small>辩才、筑城、骑马、铁炮、艺术、茶道、谋略 全部最高级。</small></span></label>
<label class="row"><input type="checkbox" data-k="hp_on"><span>体力常满<small>打工、赶路、决斗都不怕没体力。</small></span></label>
<label class="row"><input type="checkbox" data-k="trust_on"><span>功绩(信赖)拉满 10000<small>升官主要看这个值，开了升得很快。剧情节奏会被打乱，想按部就班就别开。</small></span></label>
<label class="row"><input type="checkbox" data-k="castle_on"><span>己方城池军费、军粮补满<small>当上城主/大名后有用：本势力所有城的军费、军粮保持在 30000 以上。</small></span></label>
</div>
<p class="sub">提示：这个页面关掉没关系，修改器在后台运行；关掉终端窗口才会停止。</p>
</main>
<script>
let cfg={};
async function load(){cfg=await (await fetch('/api/cfg')).json();
 document.querySelectorAll('input[data-k]').forEach(e=>{e.checked=!!cfg[e.dataset.k]});
 document.getElementById('money').value=cfg.money;
 document.getElementById('rank').value=cfg.rank||5;}
async function save(){await fetch('/api/cfg',{method:'POST',body:JSON.stringify(cfg)});}
document.querySelectorAll('input[data-k]').forEach(e=>e.addEventListener('change',()=>{cfg[e.dataset.k]=e.checked;save();}));
document.getElementById('money').addEventListener('change',e=>{cfg.money=Math.max(0,Math.min(60000,parseInt(e.target.value)||0));save();});
async function poll(){try{const s=await (await fetch('/api/status')).json();
 document.getElementById('st').textContent=s.state+(s.money?('　随身金钱：'+s.money):'');
 document.getElementById('err').textContent=s.error?('错误：'+s.error):'';
 const kv=document.getElementById('kv');kv.innerHTML='';
 for(const [k,v] of Object.entries(s.player||{})){const d=document.createElement('div');d.textContent=k+'：'+v;kv.appendChild(d);}
 document.getElementById('skipmsg').textContent=s.skip_msg||'';
 document.getElementById('finishmsg').textContent=s.finish_msg||'';
 document.getElementById('chargemsg').textContent=s.charge_msg||'';
 document.getElementById('defectmsg').textContent=s.defect_msg||'';
 document.getElementById('absorbmsg').textContent=s.absorb_msg||'';
 renderWorld(s);
}catch(e){document.getElementById('st').textContent='修改器程序已退出';}}
const open={};let townsLoaded=false;let PLACES=[];let PEOPLE=[];
function renderDefect(){const q=norm(document.getElementById('dfq').value.trim());const box=document.getElementById('dfres');
 if(!q){box.innerHTML='';return;}
 const hits=PEOPLE.filter(p=>p.key.includes(q)).slice(0,15);
 box.innerHTML=hits.length?'':'<div class="hint">没有找到（自己人、浪人、大名本人不会列出来）</div>';
 for(const p of hits){const b=document.createElement('button');b.innerHTML='<span>'+esc(p.label)+'</span><small>'+esc(p.sub)+'</small>';
  b.onclick=()=>{document.getElementById('defectmsg').textContent='处理中…';fetch('/api/defect',{method:'POST',body:JSON.stringify({id:p.id})});};
  box.appendChild(b);}}
const T2S_T='俁倉備內勢嚴國園堯宮島岡廄廣恆慶戶條櫃櫪淺滌滿澤濃濱瀧發綱織繩續缽義聖聞興莊葉規覺觀訪諏諸謙豐賀資賢躑輪連遠鈴鐮長關雜難雲飯館駿鳥鳴鵜鷲齋龍龜勝橋鄉對東時條陽齊藏樂條郎內',
      T2S_S='俣仓备内势严国园尧宫岛冈厩广恒庆户条柜枥浅涤满泽浓滨泷发纲织绳续钵义圣闻兴庄叶规觉观访诹诸谦丰贺资贤踯轮连远铃镰长关杂难云饭馆骏鸟鸣鹈鹫斋龙龟胜桥乡对东时条阳齐藏乐条郎内';
const T2S={};for(let i=0;i<T2S_T.length;i++)T2S[T2S_T[i]]=T2S_S[i];
function norm(t){return Array.from(String(t).toLowerCase()).map(c=>T2S[c]||c).join('');}
function renderSearch(){const q=norm(document.getElementById('tpq').value.trim());const box=document.getElementById('tpres');
 if(!q){box.innerHTML='';return;}
 const hits=PLACES.filter(p=>p.key.includes(q)).slice(0,15);
 box.innerHTML=hits.length?'':'<div class="hint">没有找到</div>';
 for(const p of hits){const b=document.createElement('button');b.innerHTML='<span>'+esc(p.label)+'</span><small>'+esc(p.sub)+'</small>';
  b.onclick=()=>teleport(p.kind,p.id);box.appendChild(b);}}
async function teleport(kind,id){document.getElementById('tpmsg').textContent='瞬移中…';
 await fetch('/api/teleport',{method:'POST',body:JSON.stringify({[kind]:id})});}
function esc(t){return String(t).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));}
function renderWorld(s){
 const w=s.world||{};
 const me=document.getElementById('me');me.innerHTML='';
 for(const [k,v] of Object.entries(w.me||{})){const d=document.createElement('div');d.textContent=k+'：'+v;me.appendChild(d);}
 if(!townsLoaded&&s.towns){const sel=document.getElementById('town');s.towns.forEach((t,i)=>{const o=document.createElement('option');o.value=i;o.textContent=t;sel.appendChild(o);});townsLoaded=true;}
 if(s.last_teleport)document.getElementById('tpmsg').textContent='已瞬移到「'+s.last_teleport+'」。照下面的说明进去。';
 if(w.orgs&&s.towns){const pl=[];
  s.towns.forEach((t,i)=>pl.push({kind:'town',id:i,label:t+'（城镇）',sub:'停在城镇入口',key:norm(t+' 城镇 城下町')}));
  for(const o of w.orgs)for(const c of o.castles)pl.push({kind:'castle',id:c.idx,label:c['城']+'城',sub:o['大名']+'家 · 城主 '+c['城主']+' · 兵 '+c['兵力'],key:norm(c['城']+'城 '+c['城主']+' '+o['大名']+'家 '+o['关系'])});
  const old=PLACES.length;PLACES=pl;if(!old)renderSearch();}
 if(w.orgs){const pe=[];
  for(const o of w.orgs){if(o['关系']==='本家')continue;
   for(const p of (o.people||[])){if(p['大名'])continue;
    pe.push({id:p.id,label:p['名']+(p['城主']?'（'+p['城']+'城主）':''),sub:o['大名']+'家 · '+p['身份']+' · '+p['城']+'城',
     key:norm(p['名']+' '+p['城']+'城 '+o['大名']+'家')});}}
  const first=!PEOPLE.length;PEOPLE=pe;if(first)renderDefect();}
 if(w.orgs){const sel=document.getElementById('castle');const key=w.orgs.map(o=>o.id+':'+o.castles.length).join(',');
  if(sel.dataset.key!==key){const cur=sel.value;sel.innerHTML='';
   for(const o of w.orgs){const g=document.createElement('optgroup');g.label=o['大名']+'家';
    for(const c of o.castles){const op=document.createElement('option');op.value=c.idx;op.textContent=c['城']+'城（'+c['城主']+'）';g.appendChild(op);}
    sel.appendChild(g);}
   if(cur)sel.value=cur;sel.dataset.key=key;}}
 const st=w.story;const sd=document.getElementById('story');
 if(st){let h='<div class="hint">已完成：'+(st.done.length?st.done.map(esc).join('、'):'无')+(st.current?'　｜　进行中：'+esc(st.current):'')+'</div>';
  if(st.warn)h+='<div class="no" style="margin-top:6px;font-weight:600">'+esc(st.warn)+'</div>';
  if(st.next){h+='<div style="margin-top:6px"><b>下一个：'+esc(st.next)+'</b>　<span class="hint">触发条件：✔ 已满足　✘ 还没做到（就是你要做的事）</span></div>';
   for(const c of st.checks){h+='<div class="ck '+(c.ok?'ok':'no')+'">'+(c.ok?'✔ ':'✘ 还没做到：')+esc(c.text)+(c.note&&!c.ok?'　<span class="hint">'+esc(c.note)+'</span>':'')+'</div>';}
   if(st.checks.length&&st.checks.every(c=>c.ok))h+='<div class="hint">条件都满足了，等下一次紧急会议（每次会议都要去）。</div>';}
  sd.innerHTML=h;} else if(w.error){sd.textContent=w.error;}
 const tb=document.getElementById('orgs');
 if(w.orgs){let h='<tr><th>大名</th><th>与我家</th><th>城数</th><th>总兵力</th></tr>';
  for(const o of w.orgs){h+='<tr class="org" data-id="'+o.id+'"><td>'+(open[o.id]?'▾ ':'▸ ')+esc(o['大名'])+'</td><td>'+esc(o['关系'])+'</td><td>'+o['城数']+'</td><td>'+o['总兵力']+'</td></tr>';
   if(open[o.id]){for(const c of o.castles)h+='<tr class="sub"><td>　'+esc(c['城'])+'（'+esc(c['城主'])+'）</td><td>兵 '+c['兵力']+'　防 '+c['防御']+'</td><td>费 '+c['军费']+'</td><td>粮 '+c['军粮']+'</td></tr>';
    if(o['关系']!=='本家')h+='<tr class="sub"><td colspan="4">　<button class="absorb" data-id="'+o.id+'" data-name="'+esc(o['大名'])+'">🏳 整家投降（'+esc(o['大名'])+'家全部归本家）</button></td></tr>';
    if(o.people&&o.people.length)h+='<tr class="sub"><td colspan="4">　武将：'+o.people.map(p=>esc(p['名'])+'（'+esc(p['身份'])+'·'+esc(p['城'])+(p['城主']?'城主':'')+'）').join('、')+'</td></tr>';}}
  tb.innerHTML=h;
  tb.querySelectorAll('tr.org').forEach(r=>r.onclick=()=>{open[r.dataset.id]=!open[r.dataset.id];renderWorld(s);});
  tb.querySelectorAll('button.absorb').forEach(b=>b.onclick=e=>{e.stopPropagation();
   if(!confirm('确定让 '+b.dataset.name+' 家整家投降？所有城和武将都会归本家，不能撤销（没存档的话）。'))return;
   document.getElementById('absorbmsg').textContent='处理中…';
   fetch('/api/absorb',{method:'POST',body:JSON.stringify({id:parseInt(b.dataset.id)})});});}
}
document.querySelectorAll('button[data-kind]').forEach(b=>b.addEventListener('click',()=>{
 const kind=b.dataset.kind;teleport(kind,parseInt(document.getElementById(kind).value));}));
document.getElementById('tpq').addEventListener('input',renderSearch);
document.getElementById('dfq').addEventListener('input',renderDefect);
document.getElementById('skip').addEventListener('click',()=>fetch('/api/skip',{method:'POST',body:'{}'}));
document.getElementById('setrank').addEventListener('click',()=>{const r=parseInt(document.getElementById('rank').value);cfg.rank=r;
 fetch('/api/rank',{method:'POST',body:JSON.stringify({rank:r})});});
document.getElementById('rank').addEventListener('change',e=>{cfg.rank=parseInt(e.target.value);save();});
document.getElementById('charge').addEventListener('click',()=>fetch('/api/charge',{method:'POST',body:'{}'}));
document.getElementById('finish').addEventListener('click',()=>fetch('/api/finish',{method:'POST',body:'{}'}));
document.getElementById('report').addEventListener('click',()=>fetch('/api/report',{method:'POST',body:'{}'}));
document.getElementById('ending').addEventListener('click',()=>{if(confirm('确定播放统一天下结局？结局播完游戏就结束了，记得先存档。'))fetch('/api/ending',{method:'POST',body:'{}'});});
load();poll();setInterval(poll,1000);
</script></body></html>'''


def make_handler(tr):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body, ctype):
            b = body.encode('utf-8') if isinstance(body, str) else body
            self.send_response(code)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(b)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(b)

        def do_GET(self):
            if self.path == '/':
                self._send(200, PAGE, 'text/html; charset=utf-8')
            elif self.path == '/api/cfg':
                self._send(200, json.dumps(tr.cfg, ensure_ascii=False), 'application/json')
            elif self.path == '/api/status':
                st = dict(tr.status, world=tr.world, towns=TOWNS, last_teleport=tr.last_teleport,
                          skip_msg=tr.skip_msg, finish_msg=tr.finish_msg, charge_msg=tr.charge_msg,
                          defect_msg=tr.defect_msg, absorb_msg=tr.absorb_msg)
                self._send(200, json.dumps(st, ensure_ascii=False), 'application/json')
            else:
                self._send(404, 'not found', 'text/plain')

        def do_POST(self):
            if self.path == '/api/exec' and os.environ.get('TK_DEBUG'):
                n = int(self.headers.get('Content-Length', 0))
                cmd = self.rfile.read(n).decode()
                try:
                    with tr.lock:
                        out = tr.link.ex(cmd)
                except Exception as e:  # noqa
                    out = 'ERR %r' % e
                self._send(200, out, 'text/plain; charset=utf-8')
                return
            if self.path == '/api/ending':
                w = tr.world or {}
                orgs = w.get('orgs') or []
                if len(orgs) == 1 and orgs[0].get('关系') == '本家':
                    tr.ending_armed = True
                    tr.absorb_msg = '已准备好：回游戏休息一天（在图标栏按 Esc 休息），第二天一开始就会播放统一天下的结局。'
                else:
                    tr.absorb_msg = '还有别的势力没收完，不能播结局。'
                self._send(200, '{}', 'application/json')
                return
            if self.path == '/api/absorb':
                n = int(self.headers.get('Content-Length', 0))
                try:
                    tr.pending_absorb = int(json.loads(self.rfile.read(n) or b'{}').get('id'))
                    tr.absorb_msg = '处理中…'
                    self._send(200, '{}', 'application/json')
                except (ValueError, TypeError):
                    self._send(400, '{}', 'application/json')
                return
            if self.path == '/api/defect':
                n = int(self.headers.get('Content-Length', 0))
                try:
                    tr.pending_defect = int(json.loads(self.rfile.read(n) or b'{}').get('id'))
                    tr.defect_msg = '处理中…'
                    self._send(200, '{}', 'application/json')
                except (ValueError, TypeError):
                    self._send(400, '{}', 'application/json')
                return
            if self.path == '/api/charge':
                tr.charge_msg = '处理中…'
                tr.pending_charge = True
                self._send(200, '{}', 'application/json')
                return
            if self.path == '/api/rank':
                n = int(self.headers.get('Content-Length', 0))
                try:
                    r = int(json.loads(self.rfile.read(n) or b'{}').get('rank'))
                    if 1 <= r <= 7:
                        tr.cfg['rank'] = r
                        tr.save_cfg()
                        tr.pending_rank = r
                    self._send(200, '{}', 'application/json')
                except (ValueError, TypeError):
                    self._send(400, '{}', 'application/json')
                return
            if self.path == '/api/report':
                tr.finish_msg = '处理中…'
                tr.pending_report = True
                self._send(200, '{}', 'application/json')
                return
            if self.path == '/api/finish':
                tr.finish_msg = '处理中…'
                tr.pending_finish = True
                self._send(200, '{}', 'application/json')
                return
            if self.path == '/api/skip':
                tr.skip_msg = '处理中…'
                tr.pending_skip = True
                self._send(200, '{}', 'application/json')
                return
            if self.path == '/api/teleport':
                n = int(self.headers.get('Content-Length', 0))
                try:
                    req = json.loads(self.rfile.read(n) or b'{}')
                    kind = 'castle' if 'castle' in req else 'town'
                    t = int(req.get(kind))
                    tr.pending_teleport = (kind, t)
                    tr.last_teleport = None
                    self._send(200, '{}', 'application/json')
                except (ValueError, TypeError):
                    self._send(400, '{}', 'application/json')
                return
            if self.path == '/api/cfg':
                n = int(self.headers.get('Content-Length', 0))
                try:
                    data = json.loads(self.rfile.read(n) or b'{}')
                    for k in DEFAULTS:
                        if k in data:
                            tr.cfg[k] = data[k]
                    tr.save_cfg()
                    self._send(200, '{}', 'application/json')
                except ValueError:
                    self._send(400, '{}', 'application/json')
            else:
                self._send(404, 'not found', 'text/plain')
    return H


def main():
    try:
        link = Link()
    except OSError:
        url = 'http://127.0.0.1:%d/' % WEB_PORT
        try:
            import urllib.request
            urllib.request.urlopen(url + 'api/status', timeout=2).read()
            print('修改器已经在运行了，直接打开控制面板：%s' % url)
            if '--no-browser' not in sys.argv:
                webbrowser.open(url)
            sys.exit(0)
        except OSError:
            print('端口 %d 被别的程序占用了，修改器启动不了。' % DBG_PORT)
            sys.exit(1)
    tr = Trainer(link)
    threading.Thread(target=tr.loop, daemon=True).start()
    web = ThreadingHTTPServer(('127.0.0.1', WEB_PORT), make_handler(tr))
    url = 'http://127.0.0.1:%d/' % WEB_PORT
    print('太阁立志传1 修改器已启动：%s' % url)
    print('保持这个窗口开着；关掉窗口 = 关闭修改器。')
    if '--no-browser' not in sys.argv:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        web.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
