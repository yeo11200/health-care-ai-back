# AI 건강 서비스 백엔드 프로젝트 발표 자료

## 📋 프로젝트 개요 (30초)

**프로젝트명**: AI 기반 개인 맞춤형 영양제 추천 시스템

**목적**: 사용자의 건강 정보를 분석하여 안전하고 효과적인 영양제를 추천하고, 약물 상호작용을 체크하는 AI 서비스

**핵심 가치**:

- 약물 상호작용 자동 체크로 안전성 확보
- 개인 건강 정보 기반 맞춤형 추천
- JSON 구조화 응답으로 프론트엔드 연동 용이

---

## 🛠 기술 스택 및 아키텍처 (1분)

### 기술 스택

- **FastAPI**: 고성능 비동기 웹 프레임워크
- **AWS Bedrock**: Claude 모델을 통한 AI 추론
- **boto3**: AWS 서비스 연동
- **Pydantic**: 타입 안전한 데이터 검증
- **Python 3.13**: 최신 Python 버전 활용

### 아키텍처 구조

```
프론트엔드 (React)
    ↓ HTTP Request
FastAPI 서버 (포트 8000)
    ↓ 프롬프트 생성
bedrock_client.py
    ↓ AWS SDK
AWS Bedrock (Claude 모델)
    ↓ JSON 응답
프론트엔드
```

### 프로젝트 구조

```
algo-back/
├── app/
│   ├── main.py              # FastAPI 엔드포인트 정의
│   └── bedrock_client.py    # AWS Bedrock 연동 로직
├── requirements.txt         # 의존성 관리
└── .env                     # 환경 변수 (AWS 설정)
```

---

## 🎯 핵심 기능 소개 (2분)

### 1. 일반 텍스트 생성 API

**엔드포인트**: `POST /deepseek/generate`

**기능**: 범용적인 AI 텍스트 생성

- 사용자 프롬프트를 받아 AI 응답 생성
- Temperature, Top-P 등 파라미터 조정 가능

**요청 예시**:

```json
{
  "prompt": "비타민C의 효능을 설명해주세요",
  "max_tokens": 512,
  "temperature": 0.6
}
```

### 2. 건강 정보 기반 영양제 추천 API ⭐

**엔드포인트**: `POST /health/recommend`

**핵심 기능**:

1. **약물 상호작용 체크**

   - 복용 중인 약물과 영양제 간 상호작용 분석
   - 위험한 조합 자동 감지 및 경고
   - 안전하지 않은 영양제 자동 제외

2. **종합 맞춤형 추천**
   - 나이, 성별, 체중, 흡연 여부
   - 복용 중인 약물
   - 건강 고민 (피로, 면역력 등)
   - 생활 패턴 (운동, 야근 등)
   - → 모든 정보를 종합하여 개인 맞춤 추천

**요청 예시**:

```json
{
  "profile": {
    "age": 35,
    "gender": "male",
    "weight": 70.5,
    "smoking": false,
    "medications": "아스피린",
    "concerns": ["피로", "면역력"],
    "lifestyle": ["운동", "야근"]
  }
}
```

**응답 형식** (JSON):

```json
{
  "supplements": [
    {
      "name": "비타민D",
      "reason": "야근으로 인한 햇빛 부족 보완",
      "dosage": "1일 2000IU",
      "caution": "아스피린과 함께 복용 시 출혈 위험 주의"
    }
  ],
  "summary": "약물 상호작용 경고 및 종합 추천 근거"
}
```

### 3. 프롬프트 엔지니어링

**구조화된 프롬프트 생성** (`build_health_prompt`)

- 사용자 정보를 체계적으로 정리
- AI가 JSON 형식으로 응답하도록 명확한 지시
- 약물 상호작용 체크 로직 내장
- 한국어 응답 보장

---

## ✨ 구현 특징 및 장점 (1분)

### 1. 안전성 우선 설계

- ✅ 약물 상호작용 자동 체크
- ✅ 위험한 조합 사전 차단
- ✅ 명확한 주의사항 제공

### 2. 확장 가능한 아키텍처

- 모듈화된 코드 구조 (`bedrock_client.py` 분리)
- 환경 변수 기반 설정 관리
- 타입 안전성 (Pydantic 모델)

### 3. 프론트엔드 연동 최적화

- CORS 설정 (로컬 3000, Vercel 배포 환경)
- 구조화된 JSON 응답
- RESTful API 설계

### 4. 운영 편의성

- Health Check 엔드포인트 (`GET /health`)
- 상세한 로깅 및 디버깅 정보
- 에러 핸들링 및 검증

### 5. 실무 적용 가능성

- 프로덕션 레벨 코드 구조
- 환경 변수 분리로 보안 강화
- 확장 가능한 프롬프트 시스템

---

## 🚀 데모 및 결과 (30초)

### 실행 방법

```bash
# 환경 변수 설정 (.env)
AWS_REGION=ap-northeast-2
BEDROCK_MODEL_ID=anthropic.claude-3-5-sonnet-20241022-v2:0

# 서버 실행
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### API 테스트

- **Health Check**: `GET http://localhost:8000/health`
- **영양제 추천**: `POST http://localhost:8000/health/recommend`

### 배포 환경

- 프론트엔드: https://health-care-ai-ruddy.vercel.app
- 백엔드: 로컬/서버 배포 가능

---

## 📊 발표 요약

| 항목               | 내용                             |
| ------------------ | -------------------------------- |
| **프로젝트 목적**  | AI 기반 개인 맞춤형 영양제 추천  |
| **핵심 기능**      | 약물 상호작용 체크 + 맞춤형 추천 |
| **기술 스택**      | FastAPI + AWS Bedrock (Claude)   |
| **주요 특징**      | 안전성, 확장성, 실무 적용 가능   |
| **API 엔드포인트** | `/health/recommend` (POST)       |

---

## 🎯 향후 계획

- [ ] 다양한 AI 모델 지원 (gpt-oss-20b 등)
- [ ] 데이터셋 구축 및 검증
- [ ] 성능 최적화 및 캐싱
- [ ] 모니터링 및 로깅 시스템 강화

---

**발표 시간**: 약 5분
**핵심 메시지**: 안전하고 개인화된 AI 건강 서비스 구현
