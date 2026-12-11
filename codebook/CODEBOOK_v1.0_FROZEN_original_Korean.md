# Codebook v1.0 — FROZEN
Climate Prediction-to-Protection Gap
Freeze date: 2026-08-29
Status: FROZEN. 변경 시 §9 절차 필수.

---

## 0. 메타데이터 규칙

- 사건 timezone은 event metadata에 고정한다. AHR2021 = Europe/Berlin.
- 모든 시각은 해당 사건 현지시각으로 기록한다. UTC 변환은 분석 단계에서 코드로 수행한다.
- raw fact와 derived variable은 분리한다. 파생값은 CSV에 입력하지 않는다.

---

## 1. 분석단위

```
main unit        Country × Major Disaster Event
mechanism sub-unit   event × zone / population segment
```

sub-unit은 다음 셋 중 하나 때문에 상위단위로 합치면 판정이 왜곡될 때만 생성한다.

1. mobility constraint 차이
2. warning 차이
3. protective action 차이

모든 시설·마을을 행으로 만들지 않는다.

AHR2021 확정 sub-unit:

```
KREIS               군 단위 행정·경보 (상위 맥락)
SINZIG_GEN          Sinzig 일반 주민            ← 비교 대상 1
LEBENSHILFE         Lebenshilfe 이동제약 거주인  ← 비교 대상 2
BADBODENDORF_CARE   corroboration only. 확장 수집 금지
BNA                 corroboration only
EVENT               사건 수준 판정
```

---

## 2. 필수 컬럼 (14)

```
event_id
sub_unit
variable
value
time_start
time_end
time_precision
evidence_status
execution_state
actionability_scope
directive_strength
source_id
source_section
exact_basis
```

모든 행은 위 컬럼으로 역추적 가능해야 한다.

---

## 3. evidence_status — 허용값 3개

```
OBSERVED     행동 또는 상태가 공식자료에서 확인됨
VERIFIED_0   완전한 관찰창과 공식자료로 해당 행동이 없었음이 확인됨
UNRESOLVED   현재 자료로 판단 불가
```

규칙:

- PROVISIONAL은 evidence_status에 사용하지 않는다. 추정은 분석 단계에서 파생값으로 처리한다.
- not observed ≠ no action. UNRESOLVED를 0으로 코딩하지 않는다.
- closed observation window 없이 non-conversion을 주장하지 않는다.
- **UNRESOLVED에도 provenance를 기록한다.** source_id와 source_section 또는 search_scope를 채우고 exact_basis에 무엇을 확인했는지 적는다. 이것을 VERIFIED_0으로 바꾸지 않는다.

---

## 4. 시간 필드

```
time_start
time_end        구간일 때만
time_precision  아래 6개 중 하나
```

time_precision:

```
EXACT        분 단위 명시
WINDOW       시작·종료가 명시된 구간
APPROXIMATE  약 / gegen / etwa 등 근사 표현
DATE_ONLY    날짜만
ORDER_ONLY   시각 없음. 순서만 확인됨
UNKNOWN      시각 정보 없음
```

---

## 5. 정보시각 3분리

하나의 timestamp로 합치지 않는다.

```
T_source     예보·감시기관의 정보 산출시각
T_authority  책임 행정·실행기관의 정보 수신시각
T_public     주민에게 실제 전달된 시각
```

variable명 접두어로 구분한다. 예: `T_public_warning_loudspeaker`.

---

## 6. execution_state — evidence_status와 분리

Protective Action 및 Human Action 행에만 적용한다.

```
PLANNED       계획에 포함됨
INITIATED     실행 개시 확인
PARTIAL       일부 대상에만 실행
COMPLETED     실행 완료 확인
NOT_EXECUTED  실행되지 않았음이 확인됨
UNRESOLVED    실행 여부 판단 불가
```

`PLANNED_NOT_EXECUTED` 단일값은 사용하지 않는다. 계획 사실과 실행 사실을 별도 행으로 기록한다.

---

## 7. Actionability — ordinal tier 사용 금지

두 축으로 코딩한다.

actionability_scope:

```
RISK_INFORMATION
PROPERTY_PROTECTION
HUMAN_RISK_AVOIDANCE
VERTICAL_RELOCATION
EVACUATION_PREPARATION
HORIZONTAL_EVACUATION
ACCESS_PREVENTION
MIXED
UNRESOLVED
```

directive_strength:

```
INFORMATION
ADVISORY
RECOMMENDATION
ORDER
UNRESOLVED
```

규칙:

- warning timestamp가 확인되었다고 해서 actionable information time으로 자동 코딩하지 않는다.
- 정보 내용이 불명확하면 actionability_scope = UNRESOLVED 이고, 그에 대응하는 L_actionable도 UNRESOLVED이다.
- T1/T2/T3/T4 같은 순서 등급을 만들지 않는다.

---

## 8. Protection Opportunity 및 시간값

### 8.1 개념 분리 (4개)

```
hazard_knowledge          해당 종류 위험이 과학적으로 알려져 있었는가
event_predictability      이번 특정 사건을 사전 탐지·예측할 수 있었는가
magnitude_predictability  규모·속도·공간범위를 예상할 수 있었는가
actionable_window         정보 후 실제 보호조치 수행 시간이 있었는가
```

hazard class가 알려져 있었다는 사실만으로 event_predictability를 YES로 코딩하지 않는다.

### 8.2 Protection Opportunity 2단계

```
Structural Protection Opportunity
  위험유형 인지 / 위험지역 식별 / monitoring·forecasting·warning capability /
  법적·행정적 보호수단 존재 / 구조적 이동 가능성

Operational Protection Opportunity
  이번 사건의 탐지·예측 가능성 / 규모·속도·범위 파악 정도 /
  actionable information 발생 시각 / 실제 보호조치 수행 시간
```

Operational Protection Opportunity가 없었던 사건을 governance failure로 판정하지 않는다.

IPCC hard/soft limit은 상위 이론배경으로만 사용하고 개별 사건에 직접 코딩하지 않는다.

### 8.3 raw 시간 입력 (2개)

```
hazard_onset_time    hazard process가 실제 발생·전파를 시작한 시각
L_required_basis     아래 4단계 위계 중 하나
```

L_required_basis 위계:

```
EXACT        공식 AEP / facility plan에 시간 명시
BOUNDED      공식훈련·실제 유사대피·신뢰 가능한 운영기록으로 범위 확인
QUALITATIVE  공식조사 또는 검증 가능한 전문가 판단이 당시 시간 내
             가능/불가능을 명시
UNRESOLVED   근거 없음
```

가능하면 value / range / source를 함께 기록한다. 임의 추정 금지.

RAEP의 `Planungsgröße 72 h`는 대피 소요시간이 아니라 수용시설 계획값이므로 L_required로 사용 금지.

### 8.4 파생값 (CSV에 입력하지 않는다)

Python 코드에서 자동 생성한다.

```
L_physical    = impact_time − hazard_onset_time
L_actionable  = impact_time − first_actionable_information_time
```

L_actionable 단일값은 사용하지 않는다. 필요한 경우에만 protection mode별로 파생한다.

```
L_actionable_vertical
L_actionable_horizontal
L_actionable_access
```

모든 사건에 억지로 전 항목을 만들지 않는다.

---

## 9. Outcome 정의

```
Protective Action     도로폐쇄 대피명령 철도운휴 시설폐쇄 접근통제 사전배치
Human Action          실제 대피 이동 시설퇴거 수직이동
Exposure Reduction    hazard footprint 내부에 있던 사람이 충격 전 실제로
                      감소했다는, 사망자료와 독립된 증거
Exposure Prevention   신규 진입이 실제로 차단되었다는 독립 증거
```

규칙:

- 세 개를 합치지 않는다. Exposure Prevention을 Exposure Reduction에 합산하지 않는다.
- 도로폐쇄 자체는 Protective Action = OBSERVED이며, 실제 진입 차단 증거가 없으면 Exposure Prevention = UNRESOLVED이다.
- 사망자 수·위치·피해규모로부터 Exposure Reduction을 역추론하지 않는다.
- 경보발령을 actual evacuation 또는 human protection으로 간주하지 않는다.

허용되는 Exposure Reduction 증거:

```
실제 evacuation count / 시설 evacuation roster /
대피소 등록자료 + 출발지역 확인 / mobility 자료 /
교통량·위치자료 기반 실제 이동 확인 /
병원·요양시설·학교 등 실제 인원 이동기록 /
공식 조사의 "N명이 해당 위험지역에서 evacuation 완료" 확인
```

---

## 10. CORE 자격

사건이 CORE로 남으려면 다음 둘이 모두 필요하다.

```
① actual human action evidence
② casualty-independent exposure evidence
```

하나라도 핵심적으로 확보되지 않으면 즉시 CORE → MECHANISM CASE 로 강등한다.

---

## 11. 탐색 정지 규칙

한 변수에 대해 고품질 경로 최대 3회를 확인한다. 우선순위:

```
1  정부·검찰·조사위원회 공식 조사자료
2  재난기관·지방정부 공식 chronology, 공식 과학·감시기관
3  peer-reviewed reconstruction
```

3경로에서 나오지 않으면 즉시 UNRESOLVED로 확정하고 다음으로 이동한다. 뉴스는 결측 timestamp 보완용으로만 사용한다.

---

## 12. 변경 절차

FREEZE 후 정의를 변경하려면 다음을 모두 수행한다.

1. 기존 버전 파일 보존
2. 변경 이유 기록
3. 전체 기존 사건 재코딩 필요 여부 명시

데이터가 좋은 결과를 만들도록 정의를 사후 수정하지 않는다.
Blatten이나 Osong 결과를 보고 정의를 바꾸지 않는다.

---

## 13. 출처 등록부

```
GSTA-KO-20251027
  Generalstaatsanwaltschaft Koblenz, "Verfahrenskomplex Ahrflut",
  공개 2025-10-27, 결정 Verfügungen 2025-10-15
  https://gstko.justiz.rlp.de/presse-aktuelles/detail-1/verfahrenskomplex-ahrflut
  등급 L1. 전체 Abschlussbericht은 비공개 명시.
  섹션 표기: III / IV.1 / IV.3 / IV.4.a / IV.4.b / IV.4.c / IV.4.d / V / VI / VII

KVAW-LAGE-20210714-2315
  Kreisverwaltung Ahrweiler, Update Lagebericht "Starkregen und Hochwasser
  an der Ahr", Stand 2021-07-14 23:15
  https://kreis-ahrweiler.de/update-lagebericht-starkregen-und-hochwasser-an-der-ahr/
  등급 L1 (관할 행정청 자체 상황보고)
```
