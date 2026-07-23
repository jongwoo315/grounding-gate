# Grounding Gate

Grounding Gate는 **RAG 검색 실패**를 배포 전에 디버깅하기 위한 FastAPI + React 워크벤치입니다.

또 다른 챗봇 래퍼처럼 동작하는 대신, 백엔드 워크플로를 눈에 보이게 만듭니다:

• 인제스트 픽스처와 메타데이터 계약
• 하이브리드 검색 및 리랭킹 결과
• retrieval, ranking, context construction, grounding 전반에 걸친 실패 분류
• 회귀 리뷰를 위한 트레이스 형태의 span

이 프로젝트는 의도적으로 데이터 서비스 AI 엔지니어 역할에 맞춰 설계되었습니다:

• **RAG / 지식 시스템:** 라벨링된 검색 케이스, 인용, 근거 기반 답변 검증
• **데이터 파이프라인 사고방식:** 메타데이터를 인지하는 인제스트 계약과 인덱스 리프레시 스타일의 코퍼스 픽스처
• **FastAPI 오케스트레이션:** 대시보드 데이터와 트레이스 상세를 제공하는 타입 지정 API
• **LLMOps / 옵저버빌리티:** CI로 승격할 수 있는 트레이스 span과 회귀 케이스

## Stack

• `backend/` — FastAPI + Pydantic + uv
• `frontend/` — React + Vite

## What the MVP demonstrates

1. 문서 메타데이터와 청킹 컨텍스트를 갖춘 소규모 코퍼스
2. 기대 지원 문서(expected support documents)를 포함한 Eval 케이스
3. 자동 실패 유형 분류:
   • retrieval
   • ranking
   • context construction
   • grounding
4. 파이프라인이 어디서 깨졌는지 보여주는 트레이스 레코드

## Run locally

### Backend

```bash
cd backend
uv sync
uv run uvicorn grounding_gate_backend.app:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

프런트엔드는 기본적으로 `http://127.0.0.1:8000`에서 API를 기대합니다.
필요하면 `VITE_API_BASE`로 재정의하세요.

## Verify

```bash
cd backend && uv run pytest
cd frontend && npm run build
```
