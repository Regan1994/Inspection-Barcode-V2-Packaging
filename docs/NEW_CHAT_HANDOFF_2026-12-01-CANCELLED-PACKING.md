# 校機＋包裝整合｜取消訂單的包裝進度交接

更新日期：2026-12-01（Asia/Taipei）

## 分支與範圍

- 工作分支：`Inspection-Update1-Excel`。
- 前一個本機提交：`211f5e5 feat: add overdue status filter to reports`。它尚未推送；遠端仍在 `6392353`。
- 本次修正的起因：訂單 D6927 在包裝開始後取消，明細同時顯示「目前狀態：已取消」與「包裝進度：包裝中」。

## 本次修正

- 已取消且包裝原始狀態為 `started` 的訂單，包裝進度顯示「已取消」。校機訂單明細、校機報表、Manager 閱讀器及共用的報表／Excel 欄位使用相同顯示規則。
- 「包裝中」篩選只列出校機狀態仍為 `completed` 且包裝狀態為 `started` 的訂單；已取消訂單不再混入。
- 保留資料庫原本的包裝狀態、包裝人員、開始時間和取消稽核紀錄，供追溯。這是顯示與查詢修正，沒有資料庫 migration，也沒有直接改動正式資料庫。
- 已經完成包裝才取消的訂單，仍顯示「包裝完成」以保留歷史事實。

修改檔案：`app/services.py`、`templates/_order_detail_view.html`、`templates/inspection_reports.html`、`tests/test_admin_corrections.py`。

## 驗證與發布包

- `build_exe.ps1` 完整測試：74 passed、1 skipped；PyInstaller windowed onedir 建置成功。
- ZIP：`dist/InspectionReporting-Update7-CancelledPacking-1201.zip`
- 大小：18,986,096 bytes
- SHA-256：`29DA6F027BF93B4EC0B41389D4A312155C71FA442B918EC3DF96E4DE857A5390`
- 已檢查 ZIP 不含 `.db`、`.sqlite`、`.sqlite3`，並含空的 `instance/backups/`。

## 主機更新與驗收

1. 關閉舊版，先備份正式主機的完整 `instance` 資料夾。
2. 解壓縮新版 ZIP，將舊主機完整 `instance` 帶入新版目錄；不要用 ZIP 中的空目錄覆蓋正式資料。
3. 啟動 `InspectionReporting.exe`，確認 D6927 顯示「目前狀態：已取消」、「包裝進度：已取消」，且「包裝中」篩選沒有 D6927。

本交接撰寫時，尚未對正式主機部署，也未修改正式主機資料。發布 ZIP 不納入 Git 提交。既有未追蹤的其他交接文件、`outputs/`、`tools/` 與 `.codex-attachments/` 保留原樣。
