# Taikō Risshiden (1992): Main Story Guide, How Each Event Triggers

> English translation of [主线剧情攻略.md](../主线剧情攻略.md).
> Dialogue comes from the game's MESSAGE.DAT, and the trigger conditions were read from the event-check code in MAIN.EXE, so this describes the rules **this version** actually uses.
> Updated with everything learned in a full playthrough (Okehazama → Sunomata → the Mino campaign → Kanegasaki → … → Honnōji → unification), including corrections to earlier wrong conditions.
> The trainer panel's 「📜 主线进度」 (story progress) lists the next event's conditions live: ✔ = met, ✘ = not yet.
>
> In-game terms are given in the original characters (the game is in Traditional Chinese), with an English gloss. Quoted dialogue is kept in Chinese with a translation.

---

## Four rules to remember (break them and you miss the story)

1. **Story events only trigger when you are "free".**
   The game checks main-story conditions once at the start of each day, but if you **hold a task, have finished a task without reporting it, or have a meeting waiting**, it skips the whole day.
   - So the right rhythm is: **finish the task → report to Nobunaga in his castle → go out and rest a day or two**, and the event comes.
   - Events do not start inside a meeting. If you only finish a task and never report, you can wait forever.
2. **Council meetings are held in the castle on the 1st–5th of every month.** Attend. If you skip, Maeda Toshiie comes to scold you: 「為什麼不參加會議」 ("why didn't you come to the meeting?").
3. **Never miss an emergency meeting** (「信長緊急召開會議，命令你趕快去會議室」, "Nobunaga has called an emergency meeting, go to the meeting room at once"). Almost every main-story event starts with one. Go back to the castle as soon as you get the notice.
4. Rank ladder: 步兵頭 (foot captain) → 領兵 (troop leader) → 監察 (inspector) → 奉行 (bugyō, commissioner) → 中老 (chūrō) → 家老 (karō) → 宿老 (shukurō, elder councillor).
   **Sunomata and Kanegasaki both require rank 中老 or lower**; at 家老 they never trigger. Locking your rank at 中老 with the trainer's 「🎖 职位」 is safest; unlock after Kanegasaki.

---

## Order of main events

| # | Event | In one line |
|---|---|---|
| 1 | 桶狹間會戰 Battle of Okehazama | Opening story, happens automatically |
| 2 | **墨俁築城 Building Sunomata Castle** | Your big break; you must volunteer, and there is a battle after it is built |
| — | Mino campaign (not a story event) | Turn and attack the Saitō, take Ōgaki; you may become a castle lord and be renamed Hashiba Hideyoshi here |
| 3 | **金崎殿後 Kanegasaki rearguard** | Volunteer to cover the retreat; a huge achievement |
| — | Attack the Azai (ordinary task) | Just complete it with one click; **do not destroy the Azai** |
| 4 | 姊川會戰 Battle of Anegawa | Oda–Tokugawa vs. Azai–Asakura |
| 5 | 火燒比叡山 Burning of Mount Hiei | Story event |
| 6 | 三方原會戰 Battle of Mikatagahara | Takeda marches west; Shingen dies of illness |
| 7 | 長篠會戰 Battle of Nagashino | Massed matchlocks crush Takeda Katsuyori |
| 8 | 安土築城 Building Azuchi Castle | Nobunaga's new residence |
| 9 | **討伐毛利 → 本能寺之變 Mōri campaign → Honnōji Incident** | Nobunaga dies; you march back and defeat the traitor |
| 10 | Daimyo stage → unification | Deadline: New Year 1590 |

One by one below.

---

### 1. Battle of Okehazama (automatic)

The game opens in 1560 with the Imagawa army at the border. Nobunaga ambushes the resting Imagawa Yoshimoto at Dengakuhazama. You do nothing; watch the story and normal play begins.

The opening also teaches the "Oda house rules": Ikeda explains meeting etiquette, Shibata Katsuie looks down on you, and Maeda Toshiie says he will teach you. **Toshiie is your most important friend early on**; he gives you the hint for Sunomata.

After that, attend the monthly meetings and grab tasks (selling rice, buying guns, repairing the castle, developing fields…) to build merit and rank up. With the trainer: press 「✅ 一键完成」 (complete task), then report to Nobunaga.

---

### 2. Building Sunomata Castle (the most important)

**Trigger conditions** (checked in the game code; all must hold):
- The Sunomata castle site is still empty.
- Your rank is between **步兵頭 and 中老**.
- **No Oda castle is adjacent to an Imagawa castle.**
  - ⚠ Older guides say this is "met after Okehazama". **That is wrong.** At the start, the Oda castles Washizu (鷲津), Ōdaka (大高) and Marune (丸根) border the Imagawa, and until that changes Sunomata **never comes**.
  - Fix: take those Imagawa border castles, or use the trainer's 「🤝 策反」 (defection) to bring their lords over.
- **The Saitō house still exists.**
- **Hachisuka Masakatsu is still a rōnin** (not hired by any house).
- Nobunaga, Shibata Katsuie and Maeda Toshiie are alive, in the Oda house, and not sent away.
- Nobunaga is in his own castle (not on campaign).
- And the first rule: **you hold no task and no unreported task**.

**Story flow and what you do:**
1. **Emergency meeting ①**: Nobunaga proposes a castle at Sunomata as a base against Mino. Everyone objects; you speak up that "we must do what the enemy does not expect". Nobunaga gives the job to **Shibata Katsuie**. After the meeting, tell Shibata 「在下對墨俁的地理很熟」 ("I know the Sunomata terrain well"); he refuses. That is normal.
2. Some time later, news arrives: **Shibata failed because of floods and a Saitō raid**.
3. **Emergency meeting ②**: Nobunaga asks who will take over; at first nobody dares. **Volunteer now** (「主公，我職務不高……懇切要求交給我辦」, "my lord, my post is humble… I earnestly ask you to give it to me"). Shibata interrupts and is scolded away by Nobunaga. Nobunaga gives you 10,000 貫; you say a tenth is enough.
4. After the meeting **Maeda Toshiie** stops you: **in the town below Inabayama there is a bandit chief named Hachisuka** who can help, and you should **learn some castle building first**.
5. **Learn castle building first**: without the skill, Nobunaga says 「那不行！起碼要找人教教你，然後你再來」 ("No! At least find someone to teach you, then come back"). With the trainer's max skills you can ignore this.
6. Go to the **town below Inabayama** and find Hachisuka (「蜂須賀頭目在家嗎」, "is chief Hachisuka home?"). Pay him to work for the Oda and promise to recommend him as an Oda general.
7. Return and report 「墨俁築城一事，已經順利完成了」 ("Sunomata Castle is finished"), and recommend Hachisuka Masakatsu; he formally joins the Oda.
8. **After it is built there is a battle** (older guides leave this out): the Saitō will not leave Sunomata alone, and an army battle over the castle follows.
   - **If you lose, Sunomata Castle falls to the Saitō** and you must retake it.
   - **Save before the battle** (to a new slot, do not overwrite older saves).
   - Keep the trainer's "enemy wiped on contact + no losses" on; if the march is slow, press 「⚡ 冲到敌人面前」 (charge).

**How you miss it**: if you take too long or conditions change, you hear "**XX built a castle at Sunomata overnight**" and regret 「若我在那建城就可以出名發達了」 ("if I had built it, I would have made my name"). Someone beat you to it.

> Inabayama is Saitō territory. Wandering around an enemy castle town gets you arrested as a suspicious person. Do your business and leave.

---

### Mino campaign (after Sunomata, before Kanegasaki; not a story event)

No fixed story here, just ordinary orders from the meetings: **謀略 strategy (against the 齋藤 Saitō)**, attacking Saitō castles and so on. The goal is to take Mino and set up Kanegasaki.

- **Strategy tasks** ask you to turn Saitō generals. The trainer's 「🤝 策反」 brings them over directly (a castle lord brings his castle) with no need to visit them. Report afterwards and the task succeeds.
  - Who is where: see [Castles and Generals (1562)](Castles-and-Generals-1562.md).
- **Siege tasks**: with the army-battle patches on, instant wins.
- **Becoming a castle lord → renamed Hashiba Hideyoshi**: once you have enough merit from this campaign, Nobunaga makes you a castle lord (in testing, after taking castles in Mino). See the "Interlude" section below.
- What Kanegasaki needs is **Ōgaki Castle (大垣城) in Oda hands**. You do not have to destroy the Saitō completely, but doing so does no harm.

---

### 3. Kanegasaki rearguard

**Trigger conditions** (from the code):
- Your rank is **中老 or lower** (not 家老 or 宿老).
- **Kanegasaki Castle (金崎城) belongs to the Asakura.**
- **Ōgaki Castle belongs to the Oda** (i.e. Mino is yours).
  - ⚠ Older guides say "the Saitō must be destroyed". Not accurate: the code checks who owns Ōgaki.
- The Asakura and the Azai both still exist.
- Oda–Asakura relations meet the condition (just do not ally with the Asakura).
- No task and no unreported task.

**Flow:**
1. War council: campaign against the Asakura of Echizen. Someone worries that the Azai are close to the Asakura; Nobunaga says the Azai will not betray him.
2. The army marches on Kanegasaki. Midway, news arrives: **the Azai have broken the alliance and sided with the Asakura**, cutting off the Oda line of retreat.
3. When Nobunaga orders a full retreat, **volunteer: 「主公，請你把殿軍掩護任務交給我！」** ("My lord, give me the rearguard!").
4. After the rearguard fight, **go back to the castle where Nobunaga is and see him**; only then is the event complete (older guides leave this out).
   Nobunaga thanks you in person: 「這次金崎撤退戰中你立了一大功呀」 ("you did great service in the Kanegasaki retreat"), merit +300.

**After Kanegasaki** Nobunaga usually gives you the task **「攻略（淺井長政家）」 (attack the Azai)**.
- **This is not the main story**, just an ordinary order.
- But the next story event, Anegawa, **requires the Azai to still exist**. So press 「✅ 一键完成」, report, and **do not actually destroy the Azai**, especially not Odani Castle (小谷城).
- You can unlock your rank now. Later events do not check rank, and Honnōji actually needs several Oda castle lords of rank 家老 or above.

---

### 4. Battle of Anegawa

**Trigger conditions**: Kanegasaki done; the Azai still exist; no task.

**Flow:**
1. At the war council Nobunaga says 「討伐淺井」 ("attack the Azai"). A retainer worries: 「如果我們討伐淺井長政，朝倉義景絕不會聞而不動」 ("if we attack Azai Nagamasa, Asakura Yoshikage will not sit still"). Nobunaga says he has asked his ally Tokugawa to join.
2. **Volunteer** when the army is assigned; more merit.
3. After the meeting Nobunaga marches on an Azai castle himself. **His own battle does not count.**
4. In the code, Anegawa completes in **a battle you take part in**, where one commander is **the lord of your castle** and the other is **Azai Nagamasa himself**. Finish that battle and Anegawa is complete.
   - If you are already a castle lord, the commander is you: **personally lead an army from your castle against Odani Castle** (小谷城, where Nagamasa sits).
   - If you are not, the commander is your castle's lord (usually Nobunaga); march with him against Nagamasa.
   - Castles held by other Azai generals do not count.
   - The Tokugawa are allies; the trainer will not wipe them.

After Anegawa you can attack the remaining Azai castles freely.

---

### 5. Burning of Mount Hiei

**Trigger conditions** (from the code):
- Anegawa done.
- **Sakamoto Castle (阪本城) or Nijō Castle (二條城) belongs to the Oda** (easiest: take Sakamoto from the Azai).
- Mount Hiei Castle (比叡山城) still belongs to the Honganji, and the warrior-monk leader is still on the mountain; the Honganji still exist and are hostile to the Oda.
  - So **do not attack Mount Hiei and do not destroy the Honganji**.
- Nobunaga is in his castle, not out.
- ⚠ **You must not be a castle lord**: the code requires "the lord of your castle is not you". Once you are a castle lord, in the original game Mount Hiei **never comes**.
  - The trainer patches this check out automatically while it runs, so castle lords can trigger it.
  - Conversely, Honnōji **requires you to be a castle lord**, so do not give up your castle for Hiei's sake.
- No task.

The panel's 「📜 主线进度」 shows each of these.

**How it completes** (from the code):
1. After the notice, go to the meeting in Nobunaga's castle. He decides to attack Mount Hiei.
2. After the meeting **you must lead troops to Mount Hiei Castle yourself**: the game may put you in the expedition directly, or you may need to march from your own castle with Mount Hiei as the target.
3. **As soon as your army reaches Mount Hiei Castle**, the burning of Enryaku-ji plays and the event completes. Nobunaga going alone does not count.
4. Do not attack Mount Hiei before the event starts; only after.

**Story**: Maeda Toshiie comes to call you to a war council. Nobunaga says the monks of Mount Hiei are conspiring with rebels everywhere and decides to **burn the whole of Enryaku-ji from the mountainside**. The Oda army gathers at Sakamoto and sets the fire. Mostly story; just go with the army.

---

### 6. Battle of Mikatagahara

**Trigger conditions** (from the code):
- The Oda and Tokugawa are allied.
- The Oda, Uesugi, Takeda and Tokugawa all exist; Takeda Shingen, Tokugawa Ieyasu and Nobunaga are all present.
- ⚠ The Takeda AI happens to have chosen the **Tokugawa** as its attack target. This is random and may not happen for a long time.
- ⚠ At least 2 generals based at Kiyosu are in **your castle**. True while you serve at Kiyosu, **never true** once you are a lord of another castle.
- No task.

The last two checks are removed automatically by the trainer.

**Story:**
1. Report: 「武田信玄終於邁向西進的征途」 ("Takeda Shingen has finally marched west"). The Takeda strike Tōtōmi and cut Tokugawa territory in two. Nobunaga has agreed to send reinforcements.
2. The Takeda take Futamata Castle and clash with the Tokugawa at Mikatagahara; the Tokugawa come out to fight and are beaten.
3. Later report: **the Takeda withdraw to Shinano, and Shingen has died of illness in camp**. Nobunaga: 「真是喜從天降」 ("a blessing from heaven").

> So **do not attack the Takeda or the Tokugawa** until this plays out.

---

### 7. Battle of Nagashino

**Trigger conditions:**
- Mikatagahara has happened (Shingen is dead).
- The Takeda still have at least 2 castles.
- At least 4 generals in Nobunaga's castle, and at least 4 in the castle where Asakura Yoshikage is (so **do not destroy the Asakura before Nagashino**).
- Oda–Tokugawa alliance; the Oda, Takeda and Tokugawa all exist.
- ⚠ Takeda targeting Tokugawa and Tokugawa targeting Takeda (random AI state): removed by the trainer.

**Story:**
1. 「武田勝賴的軍隊包圍了長篠城，德川請求我們增援」 ("Takeda Katsuyori has besieged Nagashino; the Tokugawa ask for help"): go to the meeting at once.
2. Someone warns that Mikatagahara went badly; **someone proposes 「用洋槍」 (use firearms)**: massed matchlocks against the Takeda cavalry.
3. **Someone is sent to buy guns**; grab this task for merit.
4. Spread the rumor that the Oda fear the Takeda and are slow to reinforce, lure the Takeda out, and shatter their cavalry with matchlocks at Shitaragahara.

---

### 8. Building Azuchi Castle

**Trigger conditions**: the Oda hold Ōmi (the former Rokkaku castles), with no enemy castles nearby; the Saitō are destroyed; Oda national strength reaches a certain level.

**Story**: report that 「在近江已建成供主公居住的新城」 ("a new castle for our lord has been built in Ōmi"). Azuchi Castle, five stories outside and seven inside, is complete. Pure story.

> ⚠ **After Azuchi is built, Nobunaga moves into Azuchi Castle**, and you will not find him at Kiyosu any more. Entering Kiyosu just shows a few lines and sends you back out.
> From then on, reports and meetings are at **Azuchi Castle** (teleport: search 安土).

---

### ★ Interlude: becoming a castle lord → renamed Hashiba Hideyoshi

This is not a fixed-date event; it **depends on your promotion progress and whether a castle is free**. In testing it happened after taking castles in the Mino campaign (earlier than older guides say).

When Nobunaga considers promoting you, he may refuse in these ways:

| What Nobunaga says | Meaning | What to do |
|---|---|---|
| 「你教養太差，你要學習茶道和舞蹈」 ("your refinement is poor; learn tea and dance") | Not cultured enough | Learn **tea ceremony** and **art** (max skills covers it) |
| 「你的能力至少要有三點超過別人才行」 ("at least three of your abilities must exceed others") | Abilities too low | At least 3 outstanding abilities (max abilities covers it) |
| 「沒有合適的城」 ("no suitable castle") | No free castle right now | Take a new castle |
| 「暫時在我手下工作」 ("work under me for now") | Not yet | Keep earning merit |

When you become a castle lord Nobunaga says 「木下藤吉郎的名字不夠力量，改個與城主身份相符的名字吧」 ("the name Kinoshita Tōkichirō lacks weight; take a name fit for a castle lord"). You take one character each from **Niwa Nagahide** and **Shibata Katsuie** and become **Hashiba Hideyoshi**. Castle-lord commands (administration, personnel, sending troops…) unlock.

- Being a castle lord **does not affect Sunomata or Kanegasaki**: those check rank (中老 or lower), not lordship.
- Castle lord is a separate appointment; the trainer's 「🎖 职位」 cannot set it.

> At this point you can also ask Nobunaga for a deputy. Asking for Toshiie is refused (「利家是我的心腹」, "Toshiie is my right hand"); asking for Mitsuhide sets off a scene where Mitsuhide resents it.

---

### 9. Mōri campaign → Honnōji Incident (the turning point)

**Trigger conditions** (from the code; all must hold):
- **You are a castle lord.**
- **At least 3 daimyo houses destroyed.**
- The Oda have **more than 2 castle lords of rank 家老 or above** (i.e. at least 3). Ideally you are one; unlock your rank and set 宿老 now.
- Nobunaga is alive.
- **Nijō Castle (二條城) and Shōryūji Castle (勝龍寺城)** (the Kyoto area) both belong to the Oda.
- Oda national strength (total administration of all castles) is 1600 or more.
- No task.

**How it actually plays out** (confirmed in play):
1. Notice: 「討伐毛利的命令已下達給你，請趕快回城接受命令」 ("the order to campaign against the Mōri has been issued to you; return to your castle to receive it"). "Your castle" means **your own castle**, not Nobunaga's.
2. In your castle, choose **出兵 (send troops)** and march on any Mōri castle (Miki 三木 is closest). At this stage, choosing 出兵 may first play a war council instead of sending an army right away; carry on until your army is actually marching.
3. On the way, narration: your elite troops have surrounded the castle, and "an unfortunate event changed the course of Hashiba Hideyoshi's life". **Honnōji**: Akechi Mitsuhide declares 「敵人在本能寺」 ("the enemy is at Honnōji"), and Nobunaga dies in the flames.
4. You catch a spy carrying a secret letter to the Mōri and learn of Nobunaga's death. Your men say 「我們就成為孤軍了」 ("we are cut off"); you answer 「我有個起死回生的辦法」 ("I have a way to turn this around"):
   **Make peace with the Mōri before the news spreads, then march back at once against the traitor Mitsuhide.**
5. On the way back you meet **Mitsuhide's army** (the Battle of Yamazaki). In the code, the final step is **a battle with you as commander against Akechi Mitsuhide himself**. When the engagement list appears, **pick 明智光秀**, not his other generals. Use ⚡ charge and attack.
6. Win, and you declare 「我要代替主公信長掌握軍事大權」 ("I will take up military command in place of our lord Nobunaga") and 「繼承亡主信長的遺志，完成天下統一大業」 ("I will carry on Nobunaga's will and unify the realm"). You **become daimyo and inherit the whole Oda house** (in testing: 34 castles, about 150,000 troops).

> **If you do not catch Mitsuhide**: the event still completes, but much worse. In testing you became daimyo of a new Hashiba house with only your own 7 castles, while Mitsuhide took the other 27 Oda castles and fought you.
> The game also has a branch where Mitsuhide 「遇到追殺落荒武士的強人而喪生」 ("is killed by bandits hunting fleeing samurai") (the historical "three-day reign"), and one where someone else defeats him first and you hear 「壞了，錯過千載難逢的機會了」 ("damn, I missed the chance of a lifetime").

---

### 10. Daimyo stage: unification

- Some senior Oda retainers **refuse to follow you and declare independence** (「XX宣告獨立，成為獨立城主了」, "XX has declared independence"). In testing, Miyoshi Nagayoshi and Matsunaga Hisahide broke away. Others come over to you.
- **Shibata Katsuie**: there is a later scene where Kitanoshō Castle in Echizen falls and Shibata Katsuie and Lady Oichi die in the keep.
- **Osaka Castle**: as daimyo, someone proposes 「面向瀨戶內海的大阪……要建築居城，這地方最合適」 ("Osaka, facing the Inland Sea, is the best place for your residence"). Agree and Osaka Castle is built as your capital.
- **Deadline: New Year 1590.** If you have not unified Japan by then: 「經過三十年的戰亂，沒有實現統一天下的願望」 ("after thirty years of war, the dream of unification was not realized"); Hideyoshi hands power to his retainers and becomes a monk under the name 「猿猴齋居士」.
- **How the game checks unification**: only **after a battle** (are all castles yours?) or **after a house surrenders through diplomacy** (are you the only house left?). If you finish by taking the last castle in battle, the ending plays on its own. If you finish with the trainer's whole-house surrender, press 「🏁 播放统一天下结局」 and rest one day.

**Other ways to lose**: dying in a lost battle; **being executed for angering Nobunaga** (failed tasks, talking back too often); your home castle falling.

---

## Quick checklist: when the story is stuck

| Stuck at | Check |
|---|---|
| **No event ever comes** | Do you still hold a task? Did you report it in Nobunaga's castle? Events only trigger after you report **and rest a day or two** |
| Sunomata never comes | Does any Oda castle still border the Imagawa (鷲津, 大高, 丸根)? Did you reach 家老? Do the Saitō still exist? Was Hachisuka hired by someone else? |
| Got the Sunomata task but cannot finish | Learn **castle building**, then find **Hachisuka** below Inabayama |
| Sunomata built, then lost | The Saitō counterattack won; retake the castle |
| Kanegasaki never comes | Is **Ōgaki** Oda's? Are you 家老 or higher? Is Kanegasaki still Asakura's? Do the Azai still exist? |
| Kanegasaki fought but not complete | Go see Nobunaga in his castle |
| Anegawa never comes | Did you destroy the Azai? Did you report the "attack the Azai" task? |
| A meeting every time you visit Nobunaga | Normal: while a story event is in progress, the "monthly meeting" flag is not cleared on the 6th. Back to the 1st–5th once the event ends |
| Anegawa meeting held but never completes | You (or your castle's lord) must personally fight **Azai Nagamasa himself**, e.g. at Odani |
| Mount Hiei never comes (all ✔) | You are a castle lord. The original game never triggers Hiei for lords; keep the trainer running (auto patch) and rest a day or two |
| Mikatagahara never comes | Keep the trainer running (it removes the random/lord checks); do not destroy the Takeda, Tokugawa or Uesugi |
| Nagashino never comes | Has Mikatagahara (Shingen's death) happened? Do the Takeda have only 1 castle left? Did you destroy the Asakura? |
| Honnōji never comes | Are you a castle lord (required)? 3 houses destroyed? Nijō and Shōryūji taken? 3 castle lords of 家老+? Strength 1600+? |
| Nobunaga missing at Kiyosu, you get sent out | After Azuchi he moved to Azuchi Castle; report and meet there |
| Cannot find Nobunaga in Azuchi either | Use the trainer's 「📮 直接交差」 to hand in the task without seeing him |
| Cannot become a castle lord | Learn tea and art; have 3 outstanding abilities; wait for a free castle |
| Unified everything but no ending | The game only checks after a battle or a surrender; press 「🏁 播放统一天下结局」 and rest a day |

---

*With the trainer on, abilities, skills and money are already taken care of. Watch just three things: "report right after each task", "stay at 中老 or below until Kanegasaki", and "do not destroy houses the story still needs". See the [Trainer Guide](Trainer-Guide.md).*
