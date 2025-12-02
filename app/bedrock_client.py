# app/bedrock_client.py
import os
import json
import logging

import boto3
from dotenv import load_dotenv

log = logging.getLogger(__name__)

# ============================================================
# 1. .env 로드 & 필수 ENV 변수 확인
# ============================================================
load_dotenv()


def require_env(key: str) -> str:
    v = os.getenv(key)
    if not v:
        raise RuntimeError(f"[ENV ERROR] '{key}' 값이 설정되지 않았습니다. .env에서 값을 설정하세요.")
    return v


AWS_REGION = require_env("AWS_REGION")
BEDROCK_MODEL_ID = require_env("BEDROCK_MODEL_ID")

print("[BEDROCK] AWS_REGION       =", AWS_REGION)
print("[BEDROCK] BEDROCK_MODEL_ID =", BEDROCK_MODEL_ID)

# ============================================================
# 2. Bedrock Runtime 클라이언트 생성
# ============================================================
session = boto3.Session(region_name=AWS_REGION)
bedrock = session.client(
    service_name="bedrock-runtime",
    region_name=AWS_REGION,
)


# ============================================================
# 3. 프롬프트 유틸
# ============================================================
def build_prompt(user_prompt: str) -> str:
    """
    필요하면 여기서 system 스타일 맞추거나 prefix, suffix 추가.
    지금은 그냥 trim만.
    """
    return user_prompt.strip()


def build_health_prompt(
    age: int,
    gender: str,
    weight: float,
    smoking: bool,
    medications: str | None = None,
    concerns: list[str] | None = None,
    lifestyle: list[str] | None = None,
) -> str:
    """
    건강 정보 기반 영양제 추천 및 약물 상호작용 체크를 위한 프롬프트 생성.
    """
    gender_text = "남성" if gender == "male" else ("여성" if gender == "female" else "기타")
    smoking_text = "흡연" if smoking else "비흡연"
    medications_text = medications or "없음"
    concerns_text = ", ".join(concerns) if concerns and len(concerns) > 0 else "없음"
    lifestyle_text = ", ".join(lifestyle) if lifestyle and len(lifestyle) > 0 else "없음"

    prompt = f"""건강 정보 기반 영양제 추천 및 약물 상호작용 체크.

사용자: {age}세 {gender_text}, {weight}kg, {smoking_text}

복용 중인 약물: {medications_text}

건강 고민: {concerns_text}

생활 패턴: {lifestyle_text}

다음 두 가지를 수행하세요:

1. 약물 상호작용 체크:

   - 복용 중인 약물과 추천할 영양제 간의 상호작용을 분석하세요

   - 위험한 조합이 있으면 caution 필드에 명시하세요

   - 복용 중인 약물과 함께 섭취하면 안 되는 영양제가 있으면 해당 영양제를 추천하지 마세요

2. 종합 추천:

   - 복용 중인 약물 + 생활 패턴 + 건강 고민을 모두 종합하여 추천하세요

JSON 형식으로만 출력:

{{
  "supplements": [{{"name": "한국어명", "reason": "이유", "dosage": "1일 기준 섭취 용량", "caution": "주의사항"}}],
  "summary": "요약"
}}

규칙:

1. JSON만 출력 (설명 없음)

2. supplements 최소 1개

3. name은 한국어

4. dosage는 1일 기준 섭취 용량을 명시

5. reason에는 약물+생활+고민을 종합한 추천 이유를 명시

6. caution에는 약물 상호작용, 복용 시 주의사항을 명시

7. summary에는 약물 상호작용 경고와 종합 추천 근거를 포함"""

    return prompt


# ============================================================
# 4. Claude 3.5 Sonnet v2 (Inference Profile) 호출 함수
#    - 🔥 converse API 전용
# ============================================================
def call_deepseek(
    prompt: str,
    max_tokens: int = 512,
    temperature: float = 0.6,
    top_p: float = 0.9,
) -> str:
    user_text = build_prompt(prompt)

    # ✅ boto3 Converse API용 올바른 messages 구조
    # 공식 문서 예시:
    # {
    #   "role": "user",
    #   "content": [
    #       { "text": "string" }
    #   ]
    # }
    messages = [
        {
            "role": "user",
            "content": [
                {
                    "text": user_text
                }
            ],
        }
    ]

    inference_config = {
        "maxTokens": max_tokens,
        "temperature": temperature,
        "topP": top_p,
    }

    print("[BEDROCK][REQUEST messages]", messages)
    print("[BEDROCK][INFERENCE CONFIG]", inference_config)

    response = bedrock.converse(
        modelId=BEDROCK_MODEL_ID,
        messages=messages,
        inferenceConfig=inference_config,
    )

    print("[BEDROCK][RAW RESPONSE]", response)
    log.debug("Bedrock raw response: %s", response)

    # ========================================================
    # 4-1. 응답에서 assistant 텍스트 꺼내기
    #   response["output"]["message"]["content"] 는 대략:
    #   [
    #     { "text": "...." }
    #   ]
    # ========================================================
    output = response.get("output", {})
    message = output.get("message", {})
    contents = message.get("content", [])

    texts: list[str] = []
    for block in contents:
        # block 예시: { "text": "..." } 또는 다른 타입
        if not isinstance(block, dict):
            continue

        # 가장 흔한 패턴: text가 문자열인 경우
        if isinstance(block.get("text"), str):
            texts.append(block["text"])
            continue

        # 혹시 일부 모델이 { "text": { "text": "..." } } 식으로 줄 경우 대비
        tb = block.get("text")
        if isinstance(tb, dict) and isinstance(tb.get("text"), str):
            texts.append(tb["text"])

    if texts:
        return "\n".join(texts)

    # 그래도 못 뽑았으면 전체를 JSON으로 반환해서 디버깅에 쓰도록
    return json.dumps(response, ensure_ascii=False)


# ============================================================
# 5. 단독 실행 테스트
#    - python -m app.bedrock_client 로 간단 호출 확인
# ============================================================
if __name__ == "__main__":
    test_prompt = "FastAPI에서 AWS Bedrock Claude 3.5 Sonnet을 호출하는 예제를 한 문장으로 요약해줘."
    print("[TEST] prompt:", test_prompt)
    result = call_deepseek(test_prompt)
    print("[TEST] result:", result)