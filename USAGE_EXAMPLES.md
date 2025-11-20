# MIA 사용 예시

## 🚀 시나리오별 사용 방법

### 시나리오 1: 빠른 테스트 (처음 사용)

코드가 제대로 동작하는지 빠르게 확인하고 싶을 때:

```bash
# 권한 부여
chmod +x *.sh

# 빠른 테스트 실행 (약 5-10분)
./quick_mia_test.sh
```

**특징:**
- 100개 샘플만 사용
- 1 epoch 학습
- 빠른 동작 확인

---

### 시나리오 2: 단일 데이터셋 완전 실험

특정 데이터셋으로 완전한 실험을 하고 싶을 때:

```bash
# 실험 실행 + 결과 저장
python membership_inference_attack.py --dataset wikitext2 --save

# 결과 시각화
python visualize_results.py --dataset wikitext2
```

**결과 파일:**
- `results/mia_results_wikitext2_*.json`
- `results/mia_results_wikitext2_*.csv`
- `visualizations/bar_chart_wikitext2.png`
- `visualizations/radar_chart_wikitext2.png`

---

### 시나리오 3: 모든 데이터셋 비교

여러 데이터셋의 결과를 비교하고 싶을 때:

```bash
# 모든 실험 + 자동 시각화
./run_mia_with_save.sh
```

이 스크립트는:
1. wikitext2, imdb, agnews 실험 실행
2. 각 결과를 JSON/CSV로 저장
3. 모든 데이터셋 비교 시각화 자동 생성

**생성되는 시각화:**
- `visualizations/comparison_all_datasets.png` - 비교 바 차트
- `visualizations/heatmap_all_datasets.png` - 히트맵

---

### 시나리오 4: 이미 실행한 결과만 시각화

실험은 이미 했고 시각화만 다시 하고 싶을 때:

```bash
# 모든 결과 시각화
python visualize_results.py

# 특정 데이터셋만 시각화
python visualize_results.py --dataset wikitext2
```

---

### 시나리오 5: 백그라운드 실행 (서버에서 장시간)

SSH 연결이 끊겨도 계속 실행되어야 할 때:

#### tmux 사용 (권장)

```bash
# tmux 세션 생성
tmux new -s mia_exp

# 실험 실행
./run_mia_with_save.sh

# Ctrl+B, D로 detach

# 나중에 다시 접속
tmux attach -t mia_exp
```

#### nohup 사용

```bash
# 백그라운드 실행
nohup ./run_mia_with_save.sh > experiment.log 2>&1 &

# 진행 상황 확인
tail -f experiment.log

# 프로세스 확인
ps aux | grep membership
```

---

## 📊 결과 해석 예시

### 실험 결과 예시 (wikitext2)

```
============================================================
최종 결과 요약 (wikitext2)
============================================================
공격방법                          Acc  Precision  Recall      FPR       F1
--------------------------------------------------------------------------------
Threshold (Median)              0.6800    0.6800  0.6800  0.3200  0.6800
Threshold (Percentile70%)       0.6020    0.6700  0.4020  0.1980  0.5025
Shadow (Mean)                   0.6760    0.6818  0.6600  0.3080  0.6707
Shadow (LR)                     0.6790    0.6876  0.6560  0.2980  0.6714
```

### 해석

1. **가장 좋은 방법**: Shadow (LR) - F1 score 0.6714
   - 균형잡힌 성능 (precision과 recall)
   - 낮은 FPR (오탐률 29.8%)

2. **높은 Precision 원할 때**: Threshold (Percentile70%)
   - Precision 0.6700으로 높음
   - 하지만 Recall이 낮음 (많은 member를 놓침)

3. **균형 잡힌 방법**: Threshold (Median)
   - Acc, Precision, Recall 모두 0.68로 균형
   - 가장 단순한 방법

### 메트릭 설명

- **Accuracy**: 전체 정확도 (높을수록 좋음)
- **Precision**: member로 예측한 것 중 실제 member 비율 (높을수록 좋음)
- **Recall (TPR)**: 실제 member를 member로 맞춘 비율 (높을수록 좋음)
- **FPR**: non-member를 member로 잘못 예측한 비율 (낮을수록 좋음)
- **F1**: Precision과 Recall의 조화평균 (높을수록 좋음)

---

## 🔬 고급 사용법

### 커스텀 데이터 크기

`membership_inference_attack.py`를 수정하여 더 많은 데이터 사용:

```python
# 36번째 줄 근처
data = mia.load_and_split_data(
    dataset_name,
    target_train_size=1000,  # 500 → 1000으로 변경
    target_test_size=1000,
    shadow_train_size=1000,
    shadow_test_size=1000
)
```

### 더 많은 Epoch

```python
# 39번째 줄 근처
target_model = mia.train_model(data["target_train"], model_type="target", epochs=5)  # 3 → 5
shadow_model = mia.train_model(data["shadow_train"], model_type="shadow", epochs=5)
```

### 다른 모델 사용

```python
# 29번째 줄 근처
mia = MembershipInferenceAttack(model_name="gpt2")  # distilgpt2 → gpt2
```

---

## 📁 결과 파일 관리

### 결과 백업

```bash
# 날짜별로 백업
mkdir -p backups/$(date +%Y%m%d)
cp -r results/ backups/$(date +%Y%m%d)/
cp -r visualizations/ backups/$(date +%Y%m%d)/
```

### 오래된 결과 정리

```bash
# 일주일 이상 된 결과 삭제
find results/ -name "*.json" -mtime +7 -delete
find results/ -name "*.csv" -mtime +7 -delete
```

### 결과 압축

```bash
# 결과를 tar.gz로 압축
tar -czf mia_results_$(date +%Y%m%d).tar.gz results/ visualizations/
```

---

## 🎯 실전 워크플로우

### 논문/보고서 작성용

1. **모든 실험 실행**
   ```bash
   ./run_mia_with_save.sh
   ```

2. **결과 확인**
   - `visualizations/` 폴더의 모든 그래프 확인
   - `results/` 폴더의 CSV 파일을 엑셀로 열어 표 작성

3. **특정 데이터셋 재실험 (필요시)**
   ```bash
   python membership_inference_attack.py --dataset wikitext2 --save
   python visualize_results.py --dataset wikitext2
   ```

4. **GitHub에 업로드**
   ```bash
   git add results/ visualizations/ *.py *.sh *.md
   git commit -m "Add MIA experiment results"
   git push
   ```

### 수업 발표용

1. **빠른 테스트로 데모**
   ```bash
   ./quick_mia_test.sh
   ```

2. **실시간 시각화**
   ```python
   # Jupyter Notebook에서
   from visualize_results import load_results_from_file, visualize_single_dataset
   
   data = load_results_from_file("results/mia_results_wikitext2_*.json")
   visualize_single_dataset(data)
   ```

---

## 💡 팁

### 1. GPU 메모리 부족

```bash
# 배치 크기 줄이기
# membership_inference_attack.py의 146번째 줄:
# per_device_train_batch_size=8  →  4 or 2
```

### 2. 한글 폰트 문제

```bash
# Linux
sudo apt-get install fonts-nanum
fc-cache -fv

# macOS
brew install font-nanum
```

### 3. 빠른 프로토타이핑

```bash
# 매우 작은 데이터셋으로 코드 테스트
# quick_mia_test.py에서:
# target_train_size=100  →  50
# epochs=1  →  1 (유지)
```

---

더 궁금한 점이 있으면 `GUIDE.md`, `LINUX_GUIDE.md`, `VISUALIZATION_GUIDE.md`를 참고하세요!

