# 배포 앱에서 Google Sheet 저장 설정 (Streamlit Cloud)

배포된 Streamlit 앱에서도 「Google Sheet에 저장」이 동작하려면 **Secrets**에 인증 정보를 넣어야 합니다.

---

## 1. Streamlit Cloud 대시보드에서 Secrets 열기

1. https://share.streamlit.io/ 접속 후 로그인
2. 해당 앱(예: my-first-project) 선택
3. **Settings** → **Secrets** (또는 **Secrets** 탭) 클릭

---

## 2. 필수 시크릿 추가

아래 두 가지는 **반드시** 넣어야 합니다.

| 키 | 값 | 비고 |
|----|-----|------|
| `GEMINI_API_KEY` | AI Studio에서 발급한 키 | 뉴스 요약용 |
| `GOOGLE_SHEET_ID` | 시트 URL의 `/d/` 와 `/edit` 사이 ID | 예: `13uRCI8wiNcU6t5mChMzqd_KvY0ys2VVUZZmMSDU1eY4` |

---

## 3. Google 시트 인증 (서비스 계정) — 두 가지 중 하나만

### 방법 A: JSON 문자열 한 줄로 넣기 (권장)

1. 로컬의 **credentials.json** (또는 credentials.json.json) 파일을 엽니다.
2. **전체 내용을 한 줄로** 복사합니다.  
   (줄바꿈 제거: 메모장 등에서 붙여넣기 후 한 줄로 정리해도 됨)
3. Secrets에 아래 **키**와 **값**을 추가합니다.

**키:**

```text
google_credentials_json
```

**값:** (아래는 예시 형식, 본인 파일 내용으로 교체)

```json
{"type": "service_account","project_id":"your-project","private_key_id":"...","private_key":"-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n","client_email":"...@....iam.gserviceaccount.com","client_id":"...","auth_uri":"https://accounts.google.com/o/oauth2/auth","token_uri":"https://oauth2.googleapis.com/token","auth_provider_x509_cert_url":"https://www.googleapis.com/oauth2/v1/certs","client_x509_cert_url":"..."}
```

- 반드시 **한 줄**이어야 하고, 따옴표는 이스케이프하지 않아도 됩니다.
- Streamlit Secrets 편집기는 보통 여러 줄 텍스트를 지원하므로, 한 줄로 붙여넣기 하면 됩니다.

### 방법 B: TOML 섹션으로 넣기

Secrets 편집기가 TOML 형식이면, 아래처럼 **섹션**으로 넣을 수 있습니다.  
(실제 값은 본인 서비스 계정 JSON 내용으로 채우세요.)

```toml
[google_credentials]
type = "service_account"
project_id = "your-project-id"
private_key_id = "키ID"
private_key = """-----BEGIN PRIVATE KEY-----
MIIEvQIBADANBg...(실제 키 내용)...
-----END PRIVATE KEY-----"""
client_email = "xxx@xxx.iam.gserviceaccount.com"
client_id = "숫자"
auth_uri = "https://accounts.google.com/o/oauth2/auth"
token_uri = "https://oauth2.googleapis.com/token"
auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
client_x509_cert_url = "https://www.googleapis.com/robot/v1/metadata/x509/..."
```

- `private_key`는 **세 따옴표 `"""`** 로 감싸고, 실제 키 안의 줄바꿈은 유지합니다.

---

## 4. 시크릿 저장 후 앱 재시작

1. Secrets 화면에서 **Save** 클릭
2. 앱이 자동으로 재시작되거나, **Reboot app** 버튼이 있으면 클릭

---

## 5. 동작 확인

1. 배포 URL에서 뉴스 요약 실행 (RSS 주소 입력 → 「뉴스 요약하기」)
2. 결과 아래 **「📤 Google Sheet에 저장」** 클릭
3. 「Google Sheet에 저장되었습니다.» 메시지가 나오면 성공
4. Google 시트에서 **newsroom_db** 시트를 열어 새 행이 추가됐는지 확인

---

## 6. 오류가 날 때

| 메시지 | 확인할 것 |
|--------|------------|
| Google Sheet ID가 설정되지 않았습니다 | Secrets에 `GOOGLE_SHEET_ID` 추가 여부 |
| 인증 파일을 찾을 수 없습니다 | 배포에서는 파일을 쓰지 않음 → `google_credentials_json` 또는 `[google_credentials]` 입력 여부 |
| Google Sheet 저장 중 오류 | 시트를 서비스 계정 이메일(`client_email`)과 **편집자**로 공유했는지, JSON 형식/한 줄이 맞는지 |

---

## 요약

- **Secrets에 넣을 것:** `GEMINI_API_KEY`, `GOOGLE_SHEET_ID`, `google_credentials_json`(한 줄 JSON) 또는 `[google_credentials]`(TOML 섹션)
- **시트 공유:** 해당 Google 시트를 서비스 계정 이메일로 **편집자** 공유
- 저장 후 앱 재시작하고, 「Google Sheet에 저장」 버튼으로 확인
