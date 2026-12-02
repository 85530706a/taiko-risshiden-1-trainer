# Taikō Risshiden (1992) Trainer: User Guide

> English translation of [修改器使用说明.md](../修改器使用说明.md).
> Written for players who run the trainer and just want to unify Japan as fast as possible. For the basics (rank ladder, story events, town facilities) see the [Walkthrough](Walkthrough.md). This guide only covers **how to use the trainer to cut the game down to the shortest route**.
>
> The game and the trainer panel are in Chinese. In-game terms are given in the original characters, with an English gloss.

---

## 1. Launching (do this every time)

1. Double-click **`启动游戏+修改器.command`** ("launch game + trainer").
   - It starts the trainer first (a Terminal window plus the control panel in your browser at `http://127.0.0.1:27680`), then the game.
   - **Do not close the Terminal window.** Closing it stops the trainer. Battle patches already applied stay active until you quit the game.
2. After you enter the game and load a save, the top of the panel shows 「修改器运行中 ✔」 (trainer running) and your money. 「等待进入游戏」 (waiting for the game) is normal during the intro and title screens, before the trainer can attach.
3. Launching with `启动游戏.app` alone runs the plain game without the trainer.

The trainer is a **live patcher**: it only changes the game's memory while it runs, and **never touches save files or game files**. Whatever values you have when you save (for example abilities at 100) are written into the save like any other value. Battle patches only work while the trainer is running.

---

## 2. What each switch on the panel does

| Switch | Effect | Recommendation |
|---|---|---|
| **抽签必中中间** (roulette always hits center) | In duels, every move you make is the center slot, 「拼死攻擊」 (all-out attack, highest damage multiplier) | On |
| **一击必杀** (one-hit kill, duel) | Your attacks always hit and drop the opponent's HP to 0 in one blow | On |
| **无敌** (invincible, duel) | All enemy attacks miss | On |
| **敌军一击全灭** (enemy wiped on contact) | In army battles, enemy units drop to zero troops as soon as they engage | On |
| **我军不减员** (no losses) | Your units lose no troops in combat | On |
| **锁定随身金钱** (lock money) | Money stays at the set value (default 5000 貫 kan) | On |
| **能力全满** (max abilities) | Diplomacy / Administration / Charm / Leadership / Martial = 100 | On |
| **技能全满** (max skills) | Eloquence, castle building, riding, firearms, art, tea ceremony, strategy all at top level | On |
| **体力常满** (full HP) | HP always 100 | On |
| **功绩(信赖)拉满** (max merit) | Merit locked at 10000 (the game's cap) | On if you want the fastest promotions; see below |
| **己方城池军费、军粮补满** (refill castles) | All your faction's castles keep war funds and rations at 30000+ | Turn on after you become a castle lord |

**About the "roulette"**: in this version a duel move is a five-slot menu (平常攻擊 normal attack / 前進攻擊 advancing attack / **拼死攻擊 all-out attack** / 防禦 defend / 逃走 flee). The center slot is the all-out attack, the strongest. With "roulette always hits center" on, **whatever slot you pick is executed as an all-out attack**, so just press Enter. Combined with one-hit kill, every duel ends in one round.

**About the money cap**: the game's internal cap is 6000 貫. At 6000 貫 merchants refuse to buy from you, so the default lock is 5000 貫 to leave room for selling. Change it on the panel (enter 50000 = 5000 貫; 10 = 1 貫).

---

## 2b. Live panel and teleport

- **实况** (status): date, rank, merit, whether you are in the field or in a town, and your current task, refreshed every second from game memory.
- **主线进度** (story progress): which main-story events are done, plus each trigger condition of the next event marked ✔ / ✘. A ✘ line says what to do (for example "take 大高 and 鷲津 first").
- **各方势力** (factions): each daimyo's relation to you, number of castles and total troops. Click a row to expand it and see each castle's lord, troops, defense, war funds and rations.
- **⚡ 我的部队冲到敌人面前** (charge, in the army-battle section): press it on a battle map to place your units right next to the enemy unit with the most troops (on free cells above, below, left or right), ignoring terrain and obstacles. Then order 「攻擊」 (attack). Outside a battle it tells you it cannot be used.
- **🤝 策反（必定成功）** (guaranteed defection): search an enemy general (simplified or traditional Chinese both work) and click to make him join your house. If he is a castle lord, his castle and troops come with him and the other enemy generals in that castle return to their own capital. If he is not a lord, he is moved to your castle. An active strategy (謀略) task is marked as done; report at Kiyosu (清洲城). A daimyo himself cannot be turned.
- **🏳 整家投降** (whole-house surrender; expand a faction under 各方势力): every castle and general of that house joins yours, following the game's own surrender rules (generals drop two ranks, the old daimyo stays on as lord of his capital, and the house counts as destroyed). Do not use it on houses the main story still needs. Leave the Mōri (毛利) alone until Honnōji.
- **🏁 播放统一天下结局** (play the unification ending; in the factions section): press it when you are the only house left, then rest one day in the game to get the unification ending. The game itself only checks for unification after a battle or after someone surrenders through diplomacy, so if you finished with whole-house surrender you need this button. Save first.
- **🎖 职位** (rank): pick a rank from 步兵頭 to 宿老 and press 「改职位」 (change rank); it takes effect at once. Tick 「锁定」 (lock) and the game can neither promote nor demote you. For example, lock at 中老 so you do not miss Sunomata Castle and the Kanegasaki rearguard. Castle lord is a separate appointment and daimyo comes with Honnōji; neither is set here.
- **✅ 一键完成当前任务** (complete current task): your task counts as done (no failure, no overdue). Then report to Nobunaga in his castle, any time, no need to wait for a meeting. In testing Nobunaga said "well done" and merit went up by 40.
- **📮 直接交差** (hand in directly): clears your task as if you had already reported, without visiting Nobunaga. Use it when you cannot find him in his castle. No loss if your merit is already maxed.
- **⏩ 跳到月底** (skip to month end): sets the date to the last day of the month. Rest one day in the game and it is the 1st of next month (council meetings are on the 1st–5th). Monthly salary and income are settled as usual. The button refuses while you hold an unreported task, so you do not skip a deadline. Meetings are held in Nobunaga's castle; combine with teleport.
- **瞬移** (teleport; castles and towns, usable from the field or inside a town):
  1. Be on the game's **map screen** (not in a dialogue, meeting or battle).
  2. Type a castle, town, castle lord or daimyo in the search box (simplified or traditional, e.g. 冈崎, 织田) and click a result; or pick a castle or town in the drop-down (castles are grouped by faction) and press 「瞬移」.
  3. Castle: back in the game, click the door icon (進入 "enter", second from the right). When the castle name appears, press Enter.
  4. Town: back in the game, click 「移動」 (move, the 田-shaped icon) and pick the same town in the list; you enter it immediately.
  - The map sometimes does not redraw to the destination right away. It does not affect entering.
  - You arrive the same day; no days pass.

- **Story patches (automatic, no switch)**: in the original game, *Burning of Mount Hiei* (火燒比叡山) and *Mikatagahara* (三方原) never trigger once you are a castle lord, and Mikatagahara and Nagashino (長篠) also wait until the Takeda AI happens to target the Tokugawa. While the trainer runs, these checks are removed.

## 3. Speedrun route

### Stage 1: 步兵頭 → castle lord (from 1560)

Turn on everything the panel offers right away. With **max abilities and skills**, you skip the slowest part of a normal game: working odd jobs for money and studying under masters.

1. **Attend every council meeting and volunteer for every task.** With maxed abilities your lord almost never says "your ability is still lacking".
   - Buying guns, buying horses, selling rice, repairing the castle: money is unlimited, so finish and report right away.
   - Developing new fields: Administration 100 plus your peasant background makes you the safest pick.
   - Court work: tea ceremony and art are maxed, so the nobles will not call you a boor.
2. **Building Sunomata Castle** (墨俁築城, key event): castle building is already maxed, so no need to find a rōnin to teach you. Go to the town below Inabayama (稻葉山) as usual, find Hachisuka, and pay him to help (money is locked, pay anything).
3. **Story pacing**: report as soon as a task is done, then go out and rest a day or two. Main-story events only trigger then; the game does not check the story while you hold a task. See the [Main Story Guide](Main-Story-Guide.md).
4. **Kanegasaki retreat / Battle of Anegawa**: keep "enemy wiped on contact + no losses" on for army battles, volunteer to lead the vanguard and collect maximum merit.
5. To go even faster, turn on **max merit**. From the game code, merit is the value raised when you achieve something (cap 10000), and promotion seems to depend mainly on it, so promotions come much faster. The cost is that the story pacing gets disrupted and you may miss some character events. If you want the story, leave it off; merit from battles builds up quickly anyway.

### Stage 2: castle lord → Honnōji

1. After becoming a castle lord, turn on **refill castles**. No more worrying about rations and war funds before a campaign.
2. Troops, guns and horses are still bought with castle money; war funds are locked full, so buy up to the cap.
3. As soon as the Honnōji Incident happens, **march back and defeat the traitor** (if you are too slow, someone else does it first). Army battles are invincible; just fight.

### Stage 3: daimyo → unification (deadline: New Year 1590)

1. Enemy units vanish on contact, so **formation and tactics do not matter**. Take the nearest castles one after another.
2. Castle order as in the walkthrough: branch castles first, then the main castle. Weak daimyo often surrender on their own.
3. For strong, distant houses, make an **alliance or peace** first (Diplomacy 100, Charm 100: it almost always works) and concentrate on nearby targets.
4. Assassins and duels on the road: with the three duel switches on, one strike ends it.

---

## 4. Notes

- **Save often.** The trainer never touches saves, but the game's own story branches (such as missed events) still need saves as a safety net.
- If the panel shows 「错误」 (error): usually the game is switching screens and it recovers within a second. If the error persists, close the Terminal window and double-click the launcher again.
- "Enemy wiped on contact" decides friend and foe **by battle side**: units on your side (including allies such as the Tokugawa) are never wiped; everything on the other side vanishes on contact.
- Turning a battle switch off **immediately** restores the game's original code, so you can return to normal difficulty at any time.

---

## 5. What has been tested

- ✅ Money lock, max abilities, max skills, full HP: confirmed in a real save (1560/6).
- ✅ Duel: fought Yagyū Muneyoshi (柳生宗嚴, Martial 96). His attacks missed, one strike did 100 damage, instant win, and the game was fine back on the map.
- ✅ Both army-battle switches: an early version mixed up sides (a siege at Sunomata in 1561/10 was lost once). It now decides by battle side, and every later siege at Sunomata and in Mino was won.
- ✅ Teleport, skip to month end, one-click task completion, rank change and lock, defection, ⚡ charge, whole-house surrender, unification ending: all tested in real play.
- ⚠️ Max merit and refill castles: the values are confirmed written, but their full effect on promotion speed and the story has not been played through.
