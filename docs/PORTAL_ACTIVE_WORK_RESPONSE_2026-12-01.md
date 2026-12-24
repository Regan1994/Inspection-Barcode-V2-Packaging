# 人員動向入口站｜校機系統端實作回覆

更新日期：2026-12-01（Asia/Taipei）

發布版本：`Update8-PortalActiveWork-1201`

## 已完成項目

已依「人員動向｜跨系統開發交接」完成校機系統端的唯讀 API：

```text
GET /api/portal/v1/active-work
```

此功能只讀取校機作業，不會新增、修改、取消訂單，也不會觸發掃描或改寫稽核紀錄。

## 驗證與安全規則

- 請求必須帶入 `Authorization: Bearer <服務金鑰>`。
- 服務金鑰由主機環境變數 `INSPECTION_PORTAL_API_KEY` 提供；未設定金鑰時，所有請求都會被拒絕。
- 缺少或錯誤金鑰回傳 HTTP `401`。
- 成功回傳 HTTP `200` 與 `Content-Type: application/json`。
- 所有回應含 `Cache-Control: no-store`。
- SQLite 查詢失敗時回傳 HTTP `503`，不會假裝回傳空清單。
- API 不回傳密碼、條碼、客戶資料或完整稽核紀錄。

主機部署時請用安全管道設定高強度隨機金鑰，例如在主機 PowerShell 執行：

```powershell
[Environment]::SetEnvironmentVariable('INSPECTION_PORTAL_API_KEY', '<請替換為隨機金鑰>', 'Machine')
```

設定後需重新啟動 `InspectionReporting.exe`；入口站以伺服器端保存並帶入同一把金鑰，瀏覽器端不可取得金鑰。正式環境應限制來源 IP，並優先經由 HTTPS 或可信任區網使用。

## 實際資料篩選

僅回傳符合下列條件的校機訂單：

1. 校機狀態為 `started`（已 START）。
2. 尚未完成或取消（由 `started` 狀態保證）。
3. 有校機人員姓名快照。
4. 沒有尚未恢復的缺料暫停。
5. 沒有尚未恢復的人工暫停。

同一人有多筆符合條件的進行中訂單時，全部保留，不會任意挑選一筆。

每筆資料使用現有欄位：

| API 欄位 | 資料來源 |
| --- | --- |
| `person` | `inspection_order.worker_name_snapshot` |
| `machine` | `inspection_order.machine_serial` |
| `started_at` | `inspection_order.started_at` |
| `paused_seconds` | 已恢復的 `inspection_material_pause` 與 `inspection_manual_pause` 區間總秒數 |

所有時間皆為含時區的 ISO 8601 UTC 時間。

## 回應範例

```json
{
  "items": [
    {
      "person": "王小明",
      "machine": "TEST-S001",
      "started_at": "2026-12-23T01:00:00+00:00",
      "paused_seconds": 300
    }
  ],
  "updated_at": "2026-12-23T02:00:00+00:00"
}
```

沒有進行中校機作業時：

```json
{
  "items": [],
  "updated_at": "2026-12-23T02:00:00+00:00"
}
```

## 已驗證情境

- 未提供金鑰、錯誤金鑰、未設定主機金鑰：HTTP `401`。
- 有效金鑰且無進行中作業：HTTP `200` 與空 `items`。
- 已 START、未暫停的校機訂單：正確回傳人員、機台、開始時間與已結束暫停秒數。
- 缺料暫停、人工暫停、校機完成的訂單：不回傳。
- 完整自動化測試：`76 passed, 1 skipped`。

## 入口站整合提醒

入口站可每 30 秒以伺服器端呼叫此 API；前端依 `started_at` 換算台北時間與經過時間，並扣除 `paused_seconds`。當 API 回傳 `401`、`503` 或無法連線時，校機區應顯示「資料暫時無法取得」，不能將失敗誤顯示成沒有作業。

本次功能沒有跨系統寫入需求，也沒有變更現場資料庫結構或既有資料。

## 發布資訊

新版發布包：`dist/InspectionReporting-Update8-PortalActiveWork-1201.zip`

- 大小：18,987,816 bytes
- SHA-256：`B91C6A59F72D6BDBB68503F5D388DA268D1D6DC04B5FB7C553B65039796E51B6`
- 已確認 ZIP 不含 `.db`、`.sqlite` 或 `.sqlite3`，且含空的 `instance/backups/` 目錄。

主機更新：

1. 關閉舊版程式，先備份正式主機的完整 `instance` 資料夾。
2. 解壓縮新版 ZIP。
3. 將舊版主機完整的 `instance` 資料夾帶入新版資料夾；不要用發布包中的空白 `instance` 覆蓋正式資料。
4. 在安全管道設定 `INSPECTION_PORTAL_API_KEY` 後，啟動 `InspectionReporting.exe`。
5. 使用有效 Bearer 金鑰驗證 API，並確認未授權請求回傳 `401`。
