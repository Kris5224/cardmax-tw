# 刷卡回饋雷達 CardMax TW — 免費自動部署與每週官網同步套件

本套件結合 **GitHub Pages（免費主畫面 App 網址）** + **Google AI Studio Gemini API（含 Google 搜尋即時查核銀行官網）** + **GitHub Actions（每週自動排程更新）**。

## 3 分鐘完成上線並加到 iPhone 桌面

1. **取得 Google AI Studio API Key（免費額度即可）**
   - 前往 [Google AI Studio](https://aistudio.google.com/apikey) 建立一組 `GEMINI_API_KEY`。
2. **上傳本資料夾到 GitHub**
   - 在 GitHub 建立一個新的公開（Public）Repository（例如 `cardmax-tw`），把本壓縮檔解壓後的所有檔案（含 `.github/`、`scripts/`、`index.html`、`rules.json`）上傳進去。
3. **設定自動更新金鑰與開啟網址**
   - 到 Repo 的 **Settings → Secrets and variables → Actions → New repository secret**：新增名稱 `GEMINI_API_KEY`，貼上你的 API Key。
   - 到 Repo 的 **Settings → Pages**：Branch 選 `main`、資料夾選 `/ (root)` → 按 Save。
   - 等待 1 分鐘後，即可取得你的專屬 `https://<你的帳號>.github.io/cardmax-tw/` 網址！
4. **加入 iPhone 主畫面**
   - 用 iPhone Safari 開啟該網址 → 點底部**分享按鈕** → **「加入主畫面」** → 完成！之後每次開啟都會自動同步最新 `rules.json`。
