# 破曉突擊

手機網頁上的第一人稱 3D 槍戰，玩法參考 CS 這類回合制團隊射擊：五對五炸彈模式，你和 4 個電腦隊友對上 5 個電腦敵人。

**開始玩**：https://wayuanzi-web.github.io/strike/ （手機橫拿。加到主畫面後全螢幕、沒網路也能玩）

## 玩法
- **對戰 5v5**：攻方把炸彈裝在 A 或 B 點，守方阻止或拆彈；一條命一回合，第 6 回合後換邊，先贏 7 回合獲勝。準備時間用賺來的錢買槍、護甲、投擲物。
- **練習**：4 個敵人、陣亡馬上重生、所有武器免費試。
- **新手教學**：10 步，約 2 分鐘。
- **四張地圖**：曙光倉區（破曉）、正午舊城（正午）、黃昏鐵道（黃昏）、烈日工地（午後，兩層樓、天橋、鷹架）。
- **更多模式**：個人死鬥、搶點 4v4、練槍場（反應時間與命中率）。
- **武器**：手槍、重手槍、衝鋒槍、霰彈槍、步槍、卡賓槍、狙擊槍；手榴彈、閃光彈、煙霧彈、燃燒彈；護甲會被打掉；陣亡掉槍、可以撿槍丟槍。
- **畫面與聲音**：光照貼圖的影子、人物換彈／裝彈／中彈／倒地動作、命中回饋、室內外殘響。
- **無障礙**：聲音方向提示、音效字幕、色盲友善與高對比的敵我配色。
- **成長**：等級、20 個成就、每日挑戰、槍的塗裝與隊友外框色、擊殺鏡頭；戰績可用代碼換手機帶走。
- **好友 1 對 1**：兩支手機直接連線（互傳配對碼），不用伺服器、不用帳號。
- **排行榜（選配）**：`server/` 裡的 Cloudflare Worker，部署方法見 `server/README.md`；沒部署就不顯示。
- **操作**：按鈕位置、大小、透明度自訂；固定或浮動搖桿、前進鎖定；開鏡與蹲按住或切換；陀螺儀瞄準。
- **戰績**：場數、勝率、K/D、爆頭率、命中率、各地圖、各武器、最近 10 場（存在這台裝置）。

## 操作
- 手機：左半邊拖曳移動（推到底是跑），右半邊拖曳轉視角；開火鍵按住也能拖著瞄。按鈕：開鏡、跳、蹲、換彈、換槍、投擲、自動開火、按住裝彈／拆彈、購買。
- 設定：靈敏度、開鏡靈敏度、左右手（搖桿換邊）、按鈕大小、震動、自動開火、瞄準輔助、難度、畫質（自動／省電／標準／清晰）。
- 電腦：WASD 移動、滑鼠轉視角（點畫面鎖定）、左鍵開火、右鍵開鏡、空白跳、C／Ctrl 蹲、R 換彈、1／2／Q 換槍、G 投擲物、B 購買、E 按住裝彈／拆彈、Esc 暫停。

## 開發
```
python3 src/build.py                                          # 產生 src/dist/（Artifact 版與本機測試頁）
python3 src/build.py https://wayuanzi-web.github.io/strike/   # 產生 repo 根目錄的網頁 App
python3 src/gen_icons.py                                      # 重畫 App 圖示
cd test
python3 mech.py; python3 touch.py; python3 cdn.py             # 手感、觸控、CDN 版
python3 m2mech.py; python3 m2touch.py                         # 武器、經濟、炸彈、投擲物
python3 maps.py; python3 m3ui.py; python3 m4.py               # 地圖檢查、選地圖與畫質、教學與戰績與左手模式
python3 m6.py; python3 m7.py; python3 m8a.py; python3 m8b.py; python3 m8c.py   # 操作進階、AI、武器、模式、第四張地圖
python3 m9.py; python3 m10.py                                 # 成長與留存、美術與打擊感
python3 m11.py; python3 m11lb.py; node lb-test.mjs           # 好友 1 對 1（兩個瀏覽器直連）、排行榜
python3 m2sim.py 3 ghost market                               # 整場模擬（攻守勝率）
```
槍的美術模型（步槍「曙七」、嵐式卡賓槍、鷲式狙擊槍、蜂式衝鋒槍、隼式手槍、雷式重手槍、犀式霰彈槍——泵動護木是獨立節點，每發之後往後拉 70 mm 再推回）：Blender 做真實尺寸的母模，烘成兩個 LOD 放在 `assets/guns/`（`rifle_fp.glb` 第一人稱約 2.2 萬三角形、2048 WebP 貼圖、1.3 MB；`rifle_tp.glb` 機器人手上與地上約 3,100 三角形、512 貼圖、0.19 MB；頂點量化），由 `src/parts/79-gunasset.js` 讀（自帶極簡 GLB 讀取器、不用另外載函式庫）；讀不到（例如 Artifact 單頁版）就用原本程式畫的槍。烘焙流程在 `tools/gunbake/`（`game_export.py`：減面、UV、從母模烘底色／法線／ORM、匯出 GLB；`glb_repack.py`：貼圖轉 WebP、遊戲距離調暗磨損、頂點量化）。測試：`python3 test/gun_asset.py`（大小、載入、繪製次數、截圖）、`python3 test/gun_armory.py`（塗裝、貼紙）。

第一人稱的手臂（`assets/guns/arms.glb`，0.46 MB）：MakeHuman（CC0）的前臂＋手，做成戰術手套（手背尼龍、掌心合成皮、指節橡膠護片、手指接縫與縫線、魔鬼氈腕帶）和 OCP 色系迷彩袖子（皺褶、捲起來的袖口），約 6 千三角形、1024 WebP 貼圖、17 根骨頭蒙皮；只存右手，左手在遊戲裡鏡射。每把槍在 `79-gunasset.js` 的 `GA_HANDS` 擺姿勢（手腕位置、手的方向、手肘方向、五指各三節的彎曲），右手食指平常貼著機匣、開槍時扣扳機；手榴彈也換成同一雙手。載不到就用原本程式畫的手。製作流程在 `tools/armbake/`（`arm_extract.py` 取 MakeHuman 前臂與手 → `arm_blend.py` 手套與袖子的形狀、UV、AO → `arm_paint.py` 程式畫貼圖 → `arm_glb.py` 寫 GLB；`arm_hero.py` 特寫算圖）。擺姿勢檢查：`python3 test/arm_view.py TAG GUN [hip|ads]`。

磐式輕機槍（`lmg_fp.glb` 1.07 MB、`lmg_tp.glb` 0.18 MB）只能在地圖上撿：100 發彈鏈、備彈 200、約 750 發／分、走得慢舉得慢、連射後座會回穩、蹲著穩很多。模型多兩個獨立節點：`cover` 上蓋、`belt` 一發子彈＋鏈節（遊戲裡沿 `GA_GUNS.lmg.belt.path` 排成彈鏈，每發前進一格、快打完會變短），換彈 5.5 秒的時間軸在 `GA_BELT_TRACK`、左手姿勢在 `GA_LMG_POSE`。

虎賁突擊步槍（`assault_fp.glb` 0.97 MB、`assault_tp.glb` 0.15 MB，商店 $2700）：攻方的另一把步槍——每發 40、500 發／分、後座大、跑動更不準，60 公尺戴頭盔爆頭也是一發。第一把有木頭的槍：`tools/gunbake/assault/gmat_a.py` 的 `wood()` 是程式畫的層壓木（一層層單板、膠線、木紋、毛孔、清漆、碰傷、磨到見底的邊）。機械瞄具、右側拉機柄（`bolt` 節點、每發跟著動）。

玄武無托步槍（`bullpup_fp.glb`、`bullpup_tp.glb`，商店 $3000）：守方的另一把步槍——彈匣在握把後面、全長短；第一發最準、邊走邊打最穩、舉槍開鏡最快，但換彈最慢、遠距離傷害掉最多。灰藍上殼＋黑下殼的塑膠材質在 `tools/gunbake/bullpup/gmat_b.py` 的 `shell()`；彈匣窗裡是真的一排子彈模型。左前方的拉機柄平常不動（`GA_GUNS` 的 `still`），打光換彈才由左手拉。內建瞄具的鏡筒長，開鏡用 `adsSq` 前後壓短才看得寬；`flashZ` 讓槍口火光在開鏡時被槍身擋住。

朱雀精確射手步槍（`dmr_fp.glb`、`dmr_tp.glb`，商店 $3900）：半自動（最快 0.26 秒一發，自動開火也一樣）、沒護甲身體兩發、戴頭盔爆頭再遠一發；開鏡站定極準，腰射和跑動很散。開鏡直接從槍上的瞄準鏡看出去、放大 2.8 倍：`GA_GUNS` 的 `scopeView` 在目鏡口放一片只寫深度的圓片，鏡筒內壁不畫，看得清楚的圓才夠大（佔畫面高約 44%），再套一圈平滑的圓環、鏡外壓暗。機器人每隊最多一把（狙擊型的買不起狙擊槍時五成、其他人半成）。測試 `python3 test/dmr.py`。

拉槍機的手（打光換彈）：左手從左後上方握住、手肘在下面，槍往左轉（`rack.rig`，每把可以各自寫）；虎賁、朱雀的拉機柄在右邊，由右手從槍的另一側勾（`GA_RACK_R`），滑套和機匣都看得到。換彈匣時的鏡頭角度也可以用 `GA_GRAB` 的 `frame` 每把各自寫。測試 `python3 test/bullpup.py`；調姿勢 `test/pose.py`；每格時間前後比較 `test/frame_ab.py`。

換彈抓彈匣（所有有彈匣的槍共用，`79-gunasset` 的 `GA_GRAB`、`vmMagHands`）：抓的位置從模型的彈匣自己算，左手和彈匣用同一個剛體變換所以手指不會滑；`side` 從左側握、`under` 從底下托、`rack` 是打光後拉槍機（左手，或 `hand: right` 右手）；彈匣轉著卸的槍在 `GA_GUNS` 寫 `rock`。槍的傾斜角度在 `GA_MAG_FRAME`。看全部槍的換彈：`python3 test/reload_view.py TAG`；測試 `python3 test/assault.py`。

地圖武器點（`src/parts/58-pickups.js`）：位置在 `20-map.js` 每張地圖的 `guns: [x, z, 角度]`，前兩點是兩隊等距的中路爭奪點。對戰／段位／2 對 2 每回合最多一把、手槍局沒有；死鬥／搶點／狂暴／練習每點隨機、25 秒重生；練槍場旁邊一把；軍備競賽、好友對戰、教學沒有。再加一把地圖槍要做的事：模型 `assets/guns/<id>_fp.glb`／`_tp.glb`、`79-gunasset` 的 `GA_GUNS`＋`GA_HANDS`、`55-weapon` 的 `WEAPONS`（寫 `pickup: true`）與 `VM_POS`、`40-scene` 簡單備用模型、`60-bots` 的 `BOT_GUNS`／`GRIP`、`59-human` 的 `HAND_T`、`58-pickups` 的 `PT_MATCH`／`PT_POOL`、`75-rage` 的 `RAGE_ARSENAL`、`79-armory` 的 `ARM_GUNS`。

槍的模型用到才載：一開始只載手臂＋手上那把，接著全部第三人稱，其他第一人稱等閒下來一把一把載（開了省流量就只載用到的）；網址帶內容雜湊 `?v=`，沒改的模型跨版本沿用，離線快取少一個模型也裝得起來。

測試：`test/pickup.py [槍 id]`（武器點、撿換丟、重生、機器人、手感、舊存檔）、`test/sw.py`（離線快取）、`test/lmg_view.py TAG [槍 id]`（截圖）、`test/sim_batch.py run <worktree> <場數>`／`report`（對戰平衡，可中斷接續）。

經濟與機器人（這次改的）：攻方裝了彈但輸了，每人補助 300（原本 800）；全買、強起時錢只夠 2700 就買便宜的那把步槍（守方嵐式、攻方虎賁）；守方存錢或半起的回合，七成機會三個人疊同一個包點、一個人看另一點；守方願意繞 60 公尺去拿地圖槍；午夜港區守點的機器人在暗處看得遠 1.4 倍（`holdSee`）。

平衡模擬：`sim_batch.py` 跑整場（有經濟，一面倒的場很多，誤差要用場與場之間的差異算，每張圖至少 30 場才看得準）；`test/roundsim.py <worktree> <地圖> <回合數> [JSON 設定] [標籤]` 每回合重發一樣多的錢、互不影響，找原因、試旋鈕用（會分開列手槍局、輕機槍誰拿到、打法）；`test/wingsim.py` 是 2 對 2。三支都開 `game.tune.noFx`，跳過畫面和聲音，約快 10 倍。
原始碼在 `src/parts/`，依檔名順序串成一個 HTML。Three.js r160（MIT，授權在 `three-LICENSE.txt`）：Artifact 版從 jsDelivr 載入，Pages 版放在 repo 裡、離線也能玩。地圖、武器名稱與美術都是原創，貼圖與音效全部用程式產生。
