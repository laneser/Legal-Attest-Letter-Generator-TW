# Legal Attest Letter Generator - Taiwan #
台灣郵局存證信函產生器 (PDF 格式)。  
A tool for creating a legal attest letter of Taiwan - in PDF format.

![](./img/sample.png)

## Feature ##
- 輸出整齊、美觀的信函  
  The output is neat and beautiful.  

- 可指定任意數目之姓名、地址  
  You can specify any number of names or addresses.  

- 可排版：只需用純文字編輯器打好內容並排版，便會反應至信函上，使內容不至於擁擠  
  Support indentation: The only thing you have to do is typing your main article and indenting them on a text editor. The output will reflect your indentation so that the main article won't look crowded.  

- 可免費離線使用，並提供圖形介面 (GUI)  
  You can use it offline for free, with a GUI available.

- 可用 JSON 單檔描述整封信，適合交給 AI 產生與反覆修改  
  A single JSON file describes the whole letter — ideal for an AI to generate and iterate on.

- 開源：程式實作完全開放閱覽，無隱私問題，過程完全透明  
  Open source: You are free to read the code. No privacy issue. The process is totally transparent.

## Download The Latest Version ##
Please click [here](https://github.com/csterryliu/Legal-Attest-Letter-Generator-TW/releases/download/v2.1.1/Legal-Attest-Letter-Generator-TW-v2.1.1.zip). For more detail, please head to [Releases](https://github.com/csterryliu/Legal-Attest-Letter-Generator-TW/releases).

## Quick Start (recommended: uv) ##
需要 [uv](https://docs.astral.sh/uv/) 與 Python 3.14；相依套件（reportlab、pypdf）由腳本內嵌的 [PEP 723](https://peps.python.org/pep-0723/) metadata 自動解析，**不需手動設定 `PYTHONPATH` 或安裝套件**。

用單一 JSON 檔描述整封信（姓名、地址、內文），這也是最適合 AI 產生與反覆修改的方式：

```bash
uv run tw-lal-generator.py --json letter.json
```

JSON 結構請見 [`res/schema.json`](res/schema.json)，範例見 [`res/example.json`](res/example.json)：

```json
{
  "senders":   [ { "name": "王 大明", "address": "台北市..." } ],
  "receivers": [ { "name": "陳 小華", "address": "新北市..." } ],
  "cc":        [],
  "article":   "第一行...\n第二行...",
  "output":    "output.pdf"
}
```

傳統的逐一參數介面仍相容：

```bash
uv run tw-lal-generator.py article.txt \
    --senderName 王 大明 --senderAddr "台北市..." \
    --receiverName 陳 小華 --receiverAddr "新北市..."
```

圖形介面：`uv run tw-lal-generator-gui.py`

跑測試：`uv run --with pytest --with "reportlab>=4" --with "pypdf>=4" pytest`

## 讓 AI 幫你撰寫存證信函 (Claude Code Skill) ##
本專案內建一個 [Claude Code](https://claude.com/claude-code) skill，位於
`.claude/skills/tw-attest-letter/`。在此 repo 目錄開啟 Claude Code 後，skill 會在你
提到「存證信函 / attest letter」時自動載入，讓 AI 依循正確格式代勞。

典型流程：

1. 用自然語言描述需求，例如：
   > 幫我寫一封存證信函：寄件人王大明（台北市…），催告收件人陳小華（新北市…）
   > 在文到七日內返還借款十萬元。

2. AI 會依 [`res/schema.json`](res/schema.json) 產生一份 `letter.json`（姓名字距、
   每行 20 字、縮排等規則都由 skill 說明把關），並執行
   `uv run tw-lal-generator.py --json letter.json` 產出 PDF。

3. 要修改任何字句、姓名或地址，直接請 AI 改 `letter.json` 再重跑即可 —— JSON 是
   唯一真相來源，重跑就得到更新後的 PDF。

> 存證信函屬正式法律文件；當日期、金額、地址等關鍵資訊不足時，skill 會要求你補齊
> 而非自行臆造。

## How To Use It ##
Please read [Wiki](https://github.com/csterryliu/Legal-Attest-Letter-Generator-TW/wiki/).

## Dependency ##
- [reportlab](https://pypi.org/project/reportlab/) (>=4)
- [pypdf](https://pypi.org/project/pypdf/) (>=4)
- [Letter sample provided by Post Office of Taiwan](http://www.post.gov.tw/post/internet/Download/index.jsp?ID=220301)
- [Traditional Chinese font provided by National Development Council, Taiwan ](http://data.gov.tw/node/5961)

## Roadmap ##
- Keep matching PEP8

## License ##
MIT
