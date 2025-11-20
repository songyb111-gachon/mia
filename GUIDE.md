# Membership Inference Attack (MIA) 실습

## 개요

이 프로젝트는 **Membership Inference Attack (MIA)**를 실습하기 위한 코드입니다. 
공격자가 특정 데이터가 모델의 훈련 데이터에 포함되었는지(member) 여부를 추론하는 공격을 구현합니다.

## 실습 내용

### Target Model
- **distilgpt2**: GPT-2의 경량화 버전

### 데이터셋
- **wikitext2**: Wikipedia 텍스트
- **imdb**: 영화 리뷰 데이터
- **agnews**: 뉴스 기사 데이터

### 공격 방법

#### 1. Confidence 기반 공격
공격자가 임의의 데이터에 대한 Target 모델의 출력(confidence score)을 수집하고, 통계적 분포를 분석하여 threshold를 정한 후 member/non-member를 분류합니다.

- **방법1: Median Threshold**
  - 수집한 모든 score의 중앙값을 threshold로 사용
  - `confidence > threshold` → member

- **방법2: Percentile (70%) Threshold**
  - 상위 30% 정도가 member일 것이라는 가정
  - 70 percentile을 threshold로 사용

#### 2. Shadow 모델 기반 공격
공격자는 target 모델의 training set D와 전혀 다른 dataset D'으로 shadow 모델을 학습시킵니다. Shadow 모델에 대한 member/non-member label을 확실히 알고 있으므로, 이를 활용하여 공격합니다.

- **방법1: Mean 기반 Threshold**
  - D'의 member들의 shadow 모델 출력 평균과 non-member들의 shadow 모델 출력 평균의 중간 지점을 threshold로 설정
  - Target 모델 공격에 사용

- **방법2: Logistic Regression**
  - D'에 대해서 shadow 모델의 출력 값들과 label을 사용해서 Logistic Regression 모델 학습
  - 학습한 LR 모델을 target 모델 공격에 사용

## 데이터셋 분할

```
┌─────────────────────────────────────────────────────────────┐
│ Target 모델용 (공격자는 절대 모름)                            │
├──────────────────────────────────────────────────────────────┤
│  • Train (member): 500 samples                               │
│  • Test (non-member): 500 samples                            │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ 공격자용 (Shadow 모델용)                                      │
├──────────────────────────────────────────────────────────────┤
│  • Train (member): 500 samples                               │
│  • Test (non-member): 500 samples                            │
└─────────────────────────────────────────────────────────────┘
```

## 설치

```bash
pip install -r requirements.txt
```

## 실행 방법

### 1. 빠른 테스트 (권장 - 처음 실행)
```bash
# Linux/Mac
./quick_mia_test.sh

# 또는
python quick_mia_test.py
```

### 2. 단일 데이터셋 전체 실험
```bash
python membership_inference_attack.py --dataset wikitext2
```

### 3. 모든 데이터셋 실험
```bash
./run_mia.sh
```

### 4. 특정 데이터셋 선택
```bash
python membership_inference_attack.py --dataset [wikitext2|imdb|agnews]
```

## 평가 지표

- **Accuracy (Acc)**: 전체 예측 중 올바른 예측의 비율
- **Precision**: 모델이 member라고 분류한 것 중에서 실제 member인 것의 비율
- **Recall (TPR)**: 실제 member인 것 중에서 모델이 member라고 예측한 것의 비율
- **FPR (False Positive Rate)**: 실제 non-member인 것 중에서 모델이 member라고 예측한 것의 비율 (오탐)
- **F1 Score**: Precision과 Recall의 조화평균

## 예상 결과 (wikitext2 기준)

| 공격방법 | Acc | Precision | Recall (TPR) | FPR | F1 |
|---------|-----|-----------|--------------|-----|-----|
| Threshold (Median) | 0.7063 | 0.9275 | 0.5861 | 0.1736 | 0.7183 |
| Threshold (Percentile70%) | 0.6333 | 0.9380 | 0.3556 | 0.0891 | 0.5157 |
| Shadow (Mean) | 0.7366 | 0.8882 | 0.9044 | 0.4313 | 0.8963 |
| Shadow (LR) | 0.7377 | 0.8890 | 0.9025 | 0.4272 | 0.8957 |

## 주요 개념

### 공격자가 알고 있는 것 vs 모르는 것

**공격자가 모르는 것 (X)**
- Target 모델의 훈련 데이터
- 임의의 data에 대해서 member/non-member 여부

**공격자가 알고 있는 것 (O)**
- 임의의 data에 대한 Target 모델의 출력 (confidence score)

### Confidence Score 계산
- 언어 모델의 경우, perplexity의 역수를 confidence로 사용
- Loss가 낮을수록 (모델이 해당 텍스트를 잘 예측할수록) confidence가 높음
- Member 데이터는 일반적으로 더 높은 confidence를 보임

## 파일 구조

```
.
├── membership_inference_attack.py  # 메인 실습 코드
├── quick_mia_test.py               # 빠른 테스트 스크립트
├── requirements.txt                # 필요한 패키지
├── quick_mia_test.sh               # 빠른 테스트 실행 (Linux/Mac)
├── run_mia.sh                      # 전체 실험 실행 (Linux/Mac)
├── README.md                       # 프로젝트 소개
├── GUIDE.md                        # 이 파일 (상세 가이드)
└── LINUX_GUIDE.md                  # 리눅스 서버 실행 가이드
```

## 참고사항

- GPU를 사용하면 더 빠르게 실행됩니다
- 각 모델 학습은 3 epoch 진행됩니다
- 실험 시간: 데이터셋당 약 10-20분 (GPU 기준)
- CPU만 있는 경우 더 오래 걸릴 수 있습니다

## 문제 해결

### CUDA Out of Memory
- `per_device_train_batch_size`를 줄여보세요 (기본값: 8 → 4 or 2)
- `max_length`를 줄여보세요 (기본값: 128 → 64)

### 느린 실행 속도
- 데이터 샘플 크기를 줄여보세요
- GPU를 사용하거나 더 작은 모델을 사용해보세요

## 라이센스

교육용 실습 코드입니다.

