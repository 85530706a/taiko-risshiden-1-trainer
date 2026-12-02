# 太阁立志传1 热修改器 · Taikō Risshiden (1992) Live Trainer

**[中文](#中文) | [English](#english)**

---

<a id="中文"></a>

## 中文

给 KOEI《太閤立志傳》初代（1992，DOS 繁体中文版）做的**实时内存修改器**，附带从游戏代码里读出来的主线剧情攻略。

- **热修改**：只改游戏运行时的内存，不改存档、不改任何游戏文件，关掉修改器、退出游戏就恢复原样。
- **网页控制面板**：浏览器打开 `http://127.0.0.1:27680`，实时显示游戏状态。
- **纯 Python 标准库**：只要 Python 3.9+，不用装任何第三方包。

> 本仓库**不包含游戏本体**。游戏版权归 KOEI TECMO 所有，请使用你自己合法持有的游戏文件。

---

### 功能

**战斗**
- 决斗：抽签必中中间（拼死攻击）、一击必杀、无敌
- 军团战：敌军一碰兵力归零、我军不减员
- ⚡ 我的部队直接冲到最强敌军旁边（无视地形和路障）

**数值**
- 锁定随身金钱、能力全满、技能全满、体力常满、功绩拉满
- 己方城池军费、军粮补满
- 改职位（步兵头～宿老），可锁定不升不降

**移动和任务**
- 🏃 瞬移：任意城堡、城镇，支持简繁搜索
- ⏩ 跳到月底（直接到下个月评定会议）
- ✅ 一键完成当前任务、📮 直接交差（不用找信长复命）

**势力**
- 🤝 策反必定成功（城主连城带兵一起投靠）
- 🏳 整家投降：照游戏自己的投降流程，把一整家大名的城和武将收进本家
- 🏁 播放统一天下结局：用整家投降收完全国后，休息一天进入结局

**剧情**
- 📜 实时显示主线进度，下一个事件的触发条件逐条打 ✔ / ✘
- 自动剧情补丁：原版里当上城主后「火烧比叡山」「三方原会战」永远不会触发，长篠会战还要等电脑 AI 随机行动，修改器在内存里去掉这些限制
- 🗾 各方势力实时一览（城、城主、兵力、武将）

---

### 原理

DOSBox-X 的配置里打开 `mcp_server=27651` 后，DOSBox-X 会主动连到本机 `127.0.0.1:27651`。修改器就是监听这个端口的服务，连上后用 DOSBox-X 调试器命令读写内存：

- 读内存：`MEMDUMPBIN`
- 写内存：`SM seg:off bytes`
- 注入按键：通过 8042 键盘控制器端口 `OUTP 64` / `OUTP 60`

战斗、瞬移、剧情相关的功能是在内存里给游戏代码打补丁：在空闲的 DOS 内存里划出 256 字节，挂成自己的内存块（MCB 名 `TKTRAINR`）放补丁代码，再把游戏里几处调用改成跳过去。地址和数据结构都写在 [`修改器/trainer.py`](修改器/trainer.py) 的注释里。

---

### 需要什么

- 你自己的《太閤立志傳》初代 DOS 繁体中文版游戏文件（`MAIN.EXE`、`MESSAGE.DAT`、`KoeiCht.txt` 等）
- 支持 `mcp_server` 选项的 **DOSBox-X**
- Python 3.9 或更新版本

目前只在 macOS（Homebrew 装的 `dosbox-x`）上测试过。修改器本身是跨平台的 Python，其他系统要自己改启动脚本。

---

### 安装和使用

1. 把游戏文件放进 `游戏文件/` 文件夹（跟 `修改器/` 同一层）。
2. 确认 `dosbox.conf` 里有 `mcp_server=27651`。仓库里附带的就是一份可用的配置。
3. 按你的 DOSBox-X 安装位置，修改 `启动游戏.app/Contents/MacOS/launch` 里的 `dosbox-x` 路径。
4. 双击 **`启动游戏+修改器.command`**：先开修改器，再开游戏，浏览器会自动打开控制面板。
   - 也可以手动启动：`python3 修改器/trainer.py`，再自己开游戏。
5. 进入游戏、读档以后，面板顶上会显示「修改器运行中 ✔」。

目录结构：

```
.
├── 修改器/trainer.py          修改器本体（网页面板也在里面）
├── 启动游戏+修改器.command     一键启动（macOS）
├── 启动游戏.app/               只开游戏、不开修改器（macOS）
├── dosbox.conf                DOSBox-X 配置（含 mcp_server）
├── 游戏文件/                   ← 放你自己的游戏文件（不在仓库里）
├── en/                        英文版攻略
└── *.md                       攻略和说明
```

---

### 文档

- [修改器使用说明.md](修改器使用说明.md)：面板上每个按钮怎么用，以及极速通关路线
- [主线剧情攻略.md](主线剧情攻略.md)：每个主线事件的触发条件（从游戏代码读出来的）和卡关排查
- [太阁立志传1攻略.md](太阁立志传1攻略.md)：游戏基础流程
- [全国城池武将一览.md](全国城池武将一览.md)：1562 年时各家的城和武将

英文版在 [`en/`](en/) 文件夹。

---

### 免责声明

- 这是个人兴趣项目，与 KOEI TECMO 无关。
- 修改器会实时改写游戏内存。虽然不碰存档文件，但改出来的游戏状态你存档后就会存进去。**用之前请多备份存档。**

### 许可证

[MIT](LICENSE)

---

<a id="english"></a>

## English

A **live memory trainer** for KOEI's *Taikō Risshiden* (太閤立志傳, 1992), DOS Traditional Chinese edition, plus a main-story guide whose event conditions were read directly from the game code.

- **Live patching only**: it changes the running game's memory. It never edits save files or game files; close the trainer or quit the game and everything is back to normal.
- **Web control panel**: open `http://127.0.0.1:27680` in a browser to see the game state in real time.
- **Pure Python standard library**: Python 3.9+, no third-party packages.

> This repository does **not** include the game. The game is copyrighted by KOEI TECMO; use your own legally owned copy.

The control panel is in Chinese; the guides are available in English (see [Documents](#documents)).

### Features

**Battles**
- Duels: the move roulette always lands on the center (all-out attack), one-hit kill, invincibility
- Army battles: enemy units drop to zero troops on contact; your units take no losses
- ⚡ Move your units straight next to the strongest enemy unit, ignoring terrain and obstacles

**Stats**
- Lock money, max abilities, max skills, full HP, max merit
- Keep your castles' war funds and rations full
- Change rank (步兵頭 to 宿老), with an optional lock so the game cannot promote or demote you

**Travel and tasks**
- 🏃 Teleport to any castle or town, with simplified/traditional Chinese search
- ⏩ Skip to the end of the month (straight to the next council meeting)
- ✅ Complete the current task instantly; 📮 hand it in without visiting Nobunaga

**Factions**
- 🤝 Guaranteed defection (a castle lord brings his castle and troops)
- 🏳 Whole-house surrender: absorbs a daimyo's castles and generals, following the game's own surrender routine
- 🏁 Play the unification ending: after absorbing every house, rest one day to get the ending

**Story**
- 📜 Live main-story progress, with each condition of the next event marked ✔ / ✘
- Automatic story patches: in the original game, *Burning of Mount Hiei* and *Battle of Mikatagahara* never trigger once you become a castle lord, and *Battle of Nagashino* waits on random AI targeting. The trainer removes these checks in memory.
- 🗾 Live overview of every faction (castles, lords, troops, generals)

### How it works

With `mcp_server=27651` in its config, DOSBox-X connects out to `127.0.0.1:27651`. The trainer is the server on that port and drives the DOSBox-X debugger:

- Read memory: `MEMDUMPBIN`
- Write memory: `SM seg:off bytes`
- Key input: through the 8042 keyboard controller ports, `OUTP 64` / `OUTP 60`

Battle, teleport and story features patch the game's code in memory. The trainer carves 256 bytes out of free DOS memory as its own memory block (MCB name `TKTRAINR`), puts its stub code there, and redirects a few calls in the game to it. Addresses and data structures are documented in the comments of [`修改器/trainer.py`](修改器/trainer.py).

### Requirements

- Your own game files for *Taikō Risshiden* (DOS Traditional Chinese edition): `MAIN.EXE`, `MESSAGE.DAT`, `KoeiCht.txt`, and so on
- **DOSBox-X** with support for the `mcp_server` option
- Python 3.9 or later

Only tested on macOS with Homebrew's `dosbox-x`. The trainer itself is cross-platform Python; on other systems you need your own launch script.

### Setup

1. Put the game files in `游戏文件/` (next to `修改器/`).
2. Make sure `dosbox.conf` contains `mcp_server=27651`. The included config already does.
3. Edit the `dosbox-x` path in `启动游戏.app/Contents/MacOS/launch` to match your install.
4. Double-click **`启动游戏+修改器.command`**. It starts the trainer, then the game, and opens the control panel in your browser.
   - Or start it by hand: `python3 修改器/trainer.py`, then launch the game yourself.
5. After you load a save in the game, the top of the panel shows 「修改器运行中 ✔」 (trainer running).

Layout:

```
.
├── 修改器/trainer.py          the trainer (web panel included)
├── 启动游戏+修改器.command     one-click launcher (macOS)
├── 启动游戏.app/               game only, no trainer (macOS)
├── dosbox.conf                DOSBox-X config (with mcp_server)
├── 游戏文件/                   ← your own game files (not in this repo)
├── en/                        English guides
└── *.md                       guides (Chinese)
```

### Documents

English translations are in [`en/`](en/):

- [Trainer Guide](en/Trainer-Guide.md): every panel control, plus a speedrun route
- [Main Story Guide](en/Main-Story-Guide.md): trigger conditions of each main-story event (read from the game code) and troubleshooting
- [Walkthrough](en/Walkthrough.md): basic walkthrough
- [Castles and Generals (1562)](en/Castles-and-Generals-1562.md): every faction's castles and generals as of 1562

The Chinese originals: [修改器使用说明.md](修改器使用说明.md), [主线剧情攻略.md](主线剧情攻略.md), [太阁立志传1攻略.md](太阁立志传1攻略.md), [全国城池武将一览.md](全国城池武将一览.md).

### Disclaimer

- A personal hobby project, not affiliated with KOEI TECMO.
- The trainer rewrites game memory live. It never touches save files, but anything it changes is written into your save when you save in the game. **Back up your saves first.**

### License

[MIT](LICENSE)
