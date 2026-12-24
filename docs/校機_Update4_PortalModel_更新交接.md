# 校機系統更新交接｜Update4-PortalModel

## 更新內容

`GET /api/portal/v1/active-work` 每筆作業新增 `model`，取自 `inspection_order.model_name_snapshot`。入口站已支援此欄位。原有 `person`、`machine`、`started_at`、`paused_seconds` 與 `updated_at` 維持不變。

Bearer 金鑰驗證、排除缺料及人工暫停、僅回傳進行中校機作業的規則維持不變。未修改資料庫結構或正式資料。

## 驗證

完整測試 78 passed、1 skipped。測試確認機型取自訂單快照，即使機型主檔改名仍回傳原快照。ZIP 已確認不含資料庫。

## 發布包

- `dist/InspectionReporting-Update4-PortalModel.zip`
- SHA-256 `65A2CF2C1D32A2FD6E27DA7C657C461B50367CDD1DB1F511A835F05B03153F58`

## 主機更新

1. 關閉舊版，備份完整 `instance` 資料夾。
2. 解壓新版，將原本完整 `instance` 帶入新版目錄。
3. 保留主機既有 `INSPECTION_PORTAL_API_KEY` 環境變數，啟動 `InspectionReporting.exe`。
4. 由入口站驗證有效金鑰可取得 `model`，暫停與完成作業不會出現在清單。

本次尚未更新正式主機。程式變更與本文件尚未提交 Git。
