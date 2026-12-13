# AICE Associate 머신러닝 이론 교본 (ml4aice)

[dl4aice](https://github.com/newids/dl4aice)(AICE Associate 딥러닝 실전 교본)를 시작하기 전에 읽는 선행 과정입니다. dl4aice가 시험장에서 쓰는 코드 패턴을 다룬다면, 이 교재는 그 코드의 바탕이 되는 이론을 다룹니다.

교재 바로가기: https://newids.github.io/ml4aice/ (저장소 Settings → Pages에서 `main` 브랜치의 `/docs` 폴더를 지정해야 열립니다)

## dl4aice와의 관계

| | ml4aice (이 저장소) | [dl4aice](https://newids.github.io/dl4aice/) |
|---|---|---|
| 다루는 것 | 머신러닝 이론: 정의, 식, 손계산 | Keras 딥러닝 코드: 시험장에서 쓰는 패턴 |
| 읽는 시기 | 먼저 | 그다음 |

dl4aice가 한 챕터로 줄인 전처리·머신러닝, 범위 밖으로 둔 역전파 유도, 표로만 제시한 손실 함수를 이 교재가 식과 손계산으로 설명합니다. 본문에서 dl4aice 챕터를 언급한 곳은 해당 챕터로 연결되고, 챕터별 대응표와 읽는 순서는 교재의 "dl4aice와 이어서 공부하기" 페이지(`docs/bridge.html`)에 있습니다. 사이트를 소개하는 공지문은 [ANNOUNCEMENT.md](ANNOUNCEMENT.md)입니다.

## 구성

| Part | 챕터 | 이어지는 dl4aice 챕터 |
|---|---|---|
| I. 준비 | Ch01 머신러닝은 무엇을 푸는가 · Ch02 이 교재에 필요한 수학 | Ch01, Ch03 |
| II. 데이터 | Ch03 데이터를 요약하는 통계 · Ch04 특성 변환과 데이터 분리의 원리 | Ch02 |
| III. 모델과 학습 | Ch05 선형회귀와 손실 함수 · Ch06 경사하강법 · Ch07 로지스틱 회귀와 교차 엔트로피 · Ch08 결정 트리와 앙상블 | Ch03, Ch05 |
| IV. 일반화와 평가 | Ch09 과적합과 일반화 · Ch10 평가지표의 정의와 해석 | Ch06, Ch07 |
| V. 딥러닝으로 넘어가기 | Ch11 선형 모델에서 신경망으로 | Ch03, Ch04 |
| VI. 딥러닝 이론 | Ch12 층이 여럿인 신경망의 역전파 · Ch13 신경망을 학습시키는 최적화 · Ch14 신경망의 과적합 대응 | Ch03~Ch06 |

그 밖에 종합 이론 점검 2회와 딥러닝 이론 점검 1회(회당 20문항), 부록(수식과 기호 정리, 용어집, Keras 코드와 PyTorch 코드 대응, 기초 수학 개념별 추천 영상과 짧은 설명)이 있습니다.

## 그룹 스터디

주 1회 모임을 기준으로 교재를 11주로 나눈 일정과 주차별 진행 자료(읽을 범위, 90분 진행표, 발표 분담, 함께 계산할 문제, 토론 질문), 한 장씩 넘겨 보는 발표용 슬라이드가 교재 안에 있습니다. 1~7주는 머신러닝 이론, 8~10주는 딥러닝 이론, 11주는 종합 점검입니다. 교재의 "주간 스터디 안내" 페이지(`docs/study.html`)에서 시작합니다. 스터디 참여자를 모을 때 쓸 공지문은 [STUDY_ANNOUNCEMENT.md](STUDY_ANNOUNCEMENT.md)에 있습니다.

각 챕터는 정의 → 식 → 작은 숫자로 손계산 → numpy로 확인 순서로 설명하고, 끝에 브라우저에서 바로 채점되는 개념 확인 문제(객관식·계산·서술)가 있습니다. 풀이 기록은 사용 중인 브라우저에만 저장됩니다.

## 권장 학습 순서

1. Ch01~Ch04: 문제 설정, 수학 도구, 데이터를 다루는 원리
2. Ch05~Ch07: 손실 함수와 경사하강법. dl4aice의 `compile`·`fit`을 이해하는 데 가장 직접 쓰이는 부분입니다.
3. Ch08~Ch10: 트리 계열 모델, 과적합, 평가지표
4. Ch11~Ch14: 신경망, 역전파, 최적화, 과적합 대응. 읽고 나서 dl4aice로 넘어갑니다.
5. 종합 이론 점검으로 빠진 개념을 확인합니다.

## 직접 빌드하기

```bash
npm install
pip install -r requirements.txt
python3 scripts/run_code.py --all
python3 scripts/run_pairs.py        # 선택: 부록 C의 Keras·PyTorch 코드 실행 확인 (먼저 pip install -r requirements-verify.txt)
python3 scripts/build.py
python3 scripts/check.py
node scripts/e2e.js
```

원고는 `_workspace/`에 있고 `docs/`는 빌드 결과입니다. 개발 계획은 [PLAN.md](PLAN.md), 목차와 챕터 명세는 [_workspace/01_curriculum.md](_workspace/01_curriculum.md)에 있습니다.

## 안내

Claude Code가 만든 비공인 학습 자료이며 전문가 검수를 거치지 않았습니다. 개인 학습과 스터디용 보조 교재로 사용해 주세요. 시험의 문항 수와 범위는 회차에 따라 달라질 수 있으니 KT AICE 공식 공지를 함께 확인해 주세요.
