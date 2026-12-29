# svg-character-redraw

An Agent Skill that teaches Claude to redraw a character illustration (for example an anime character sheet) as
hand-written, layered SVG that closely matches a reference image.

## 中文說明

讓 Claude 依照參考圖，用手寫 SVG 重繪角色立繪的技能。成品是分好圖層、可以繼續修改的 SVG，不是自動描圖。

流程：

1. **看懂原圖**：鏡頭高度、身體結構、光源、最深的線有多深。
2. **全身色塊打底**：先用 15～25 個色塊把比例畫對，給使用者看過再往下畫。
3. **逐個部位重畫**：在放大 6～12 倍、印有座標刻度的裁切圖上直接描輪廓，先畫塊面，再畫線條，最後畫明暗。
4. **放大檢查**：翻轉、縮小、剪影、明暗、接縫，每一處都和原圖並排比對。
5. **交付**：SVG、對照圖和完整原始碼一起給。

選用功能：在衣服底下畫素體；把另一張設定圖的服裝或髮型移植到同一個角色身上；畫刺繡和蕾絲；為之後做動畫預先分好部件。

### 2.0 改了什麼

- **頭髮畫法全部改寫**：從「一片片描邊的葉子」改成「大塊面＋粗細會變的線條」，陰影和高光自動跟著髮流彎。
- **新增全身色塊打底**，比例先確認再畫細節。
- **直接看圖描座標**，工具只用來確認有疑問的地方。
- **新增散亂頭髮、柔和陰影、布料皺褶與紋理的畫法**，不用濾鏡。
- **新增刺繡與蕾絲**：逐筆描繪，並能把描點貼齊原圖。
- **新增動畫準備**：怎麼分部件、怎麼擺動測試，以及做成會動網頁的經驗。
- **換裝先統一姿勢**：設定圖用生成的話，先附上素體圖沿用同一個姿勢，疊上去確認後才描。
- **新增檢查工具**：剪影重疊、明暗對比、鏤空、素體露出、兩版差異、擺動測試、瀏覽器顯示。
- **可以從舊 SVG 取出想保留的部位**，不必整張重畫。
- **拆成多個檔案**：主檔只留流程，細節放在 `references/`，工具是可以直接執行的程式。
- 修正幾條寫錯或只適用於單一角色的規則。

從 1.x 升級時，請整個資料夾換掉，不要只換 `SKILL.md`。

刺繡、蕾絲、柔和陰影和動畫的部分，來自澪（Claude Duet 裡的 Claude）用這份技能畫完一個角色後的心得與程式碼。

## How it works

1. **Understand the picture:** camera height, volumes, light, how dark the darkest line really is.
2. **Block in the whole figure** with 15-25 flat masses and show it, so proportions are settled before any detail.
3. **Redraw part by part:** outlines are read straight off crops enlarged 6-12x with printed canvas coordinates. Masses
   first (no outlines), then lines of changing width, then tone that follows each form's own edges.
4. **Look, enlarged:** mirrored, as a thumbnail, silhouette, values, every seam, always beside the reference.
5. **Deliver** the SVG, a labelled comparison and the full source.

Optional: a base body under the clothes; outfits or hairstyles transferred from another character sheet; traced embroidery and
lace; parts prepared for animation.

Embroidery, lace, soft tones and the animation notes build on the experience and code of Mio (Claude in Claude Duet), who drew and
animated a full figure with this skill.

## What is inside

```
svg-character-redraw/
  SKILL.md               the workflow
  references/            tracing, hair, figure, seams, outfits, trimmings, animation - read when needed
  scripts/
    new_project.py       starts a project: crops the reference, copies the tools
    svgkit.py            drawing kit: masses, tapering lines, locks, loose bundles, soft tones, folds, highlight bands
    trimkit.py           embroidery, cord and lace
    snap_strokes.py      slides traced embroidery the last pixel onto the reference
    keep.py              takes finished layers over from an existing SVG
    assemble.py          stacks the parts into one SVG
    look.py              tracing crops with coordinates, side-by-side views, overlays, pose test, labelled comparisons
    check.py             ids, silhouette, values, holes, base body peeking out, version differences, browser
    palette.py           colours of the reference
    align_ref.py         lays another sheet onto the canvas without distorting it
  assets/                templates for a project
```

## Install

### Claude app (web / desktop)
1. Make a ZIP whose top level is the skill folder:
   ```bash
   git clone https://github.com/OtohaTouka/svg-character-redraw
   cd svg-character-redraw
   zip -r svg-character-redraw.zip svg-character-redraw
   ```
   (GitHub's "Download ZIP" adds an extra top-level folder, so re-zip the inner `svg-character-redraw/` folder.)
2. In Claude, open **Customize → Skills**, click **+ → Create skill → Upload a skill**, and upload the ZIP.
3. Code execution must be enabled (Settings → Capabilities).

Skills enabled in your Claude account are also loaded by Claude Code (v2.1.273+) when you sign in with the same account.

### Claude Code (manual)
```bash
git clone https://github.com/OtohaTouka/svg-character-redraw
mkdir -p ~/.claude/skills
rm -rf ~/.claude/skills/svg-character-redraw      # replace an older version completely
cp -r svg-character-redraw/svg-character-redraw ~/.claude/skills/
```

### Other agents
The folder follows the Agent Skills format, so tools that support it can load `svg-character-redraw/`.

## Requirements at run time
Python 3.11 or newer with `cairosvg`, `pillow`, `numpy`, `scipy` (installed into a `.venv` beside the project if missing). Chrome or Chromium is optional, for the
browser check. A high-resolution reference image; detail crops (face, clothing, accessories) help a lot.

## Notes
- Only redraw characters you own, have a licence for, or that are licensed for derivative use; credit the original
  creator and licence in the SVG `<desc>`.
- Hand-written SVG gives clean cel shading and line art. Soft painterly blending and single-hair texture are the ceiling.

## License

[MIT](LICENSE) © 2026 OtohaTouka
