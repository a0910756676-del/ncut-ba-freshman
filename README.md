# 勤益企管系新生資訊站

經濟第四組專題：解決勤益新生資訊落差，先以企管系為範圍。

## 上線步驟（約 5 分鐘）
1. 到 github.com 註冊/登入，右上角 + → New repository，名稱例如 `ncut-ba-freshman`，選 Public，建立。
2. 在 repo 頁面點 uploading an existing file，把本資料夾所有檔案拖進去（index.html、data.json、scripts、.github），Commit。
   - 注意：.github 資料夾若拖不進去，改用 Add file → Create new file，檔名輸入 `.github/workflows/weekly-check.yml`，貼上該檔內容。
3. repo → Settings → Pages → Source 選 Deploy from a branch，Branch 選 main / (root)，Save。
4. 等 1-2 分鐘，網址會是 `https://你的帳號.github.io/ncut-ba-freshman/`

## 自動更新怎麼運作
- `.github/workflows/weekly-check.yml`：GitHub Actions 每週一早上自動執行，也可在 Actions 頁手動 Run workflow。
- `scripts/check_links.py`：逐一檢查 data.json 裡 35 筆官方連結，404 標「連結失效」，內容指紋改變標「內容已變更，待確認」，並更新最後確認日期，自動 commit 回 repo，網站隨之刷新。
- 人工確認後，編輯 data.json 把 status 改回「已確認」即可。

## 資料維護
所有資訊都在 data.json，一筆一個區塊：分類、新生問題、處室、部門、名稱、連結、備註、確認日期、狀態。新增資訊就複製一個區塊改內容。

https://a0910756676-del.github.io/ncut-ba-freshman/

https://a0910756676-del.github.io/ncut-ba-freshman/admin.html   #檢察系統
 有待確認資料時，每一筆會列出來：橘色框是系統自動抓的新內容，下面有「開啟官方連結核對」
 點官方連結看新公告，確認內容沒問題，就在那一筆前面**打勾**
 全部勾完，按下方綠色「下載更新後的 data.json」
 把下載的 data.json 拖進 repo 覆蓋（Add file → Upload files → Commit），跟剛剛上傳一樣
完成後那些資料狀態變「已確認」、日期自動更新，橘色提示消失。
現在打開應該會顯示「目前沒有待確認資料」，因為剛建立基準、還沒有變更。等之後官方頁面有更新、我週二回報你之後，再進去勾選就好。
