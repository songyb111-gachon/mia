# MIA 결과 시각화 가이드

## 📊 개요

이 가이드는 MIA 실험 결과를 저장하고 시각화하는 방법을 설명합니다.

## 🚀 빠른 시작

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. 실험 실행 및 결과 저장

```bash
# 단일 데이터셋 (결과 저장)
python membership_inference_attack.py --dataset wikitext2 --save

# 모든 데이터셋 (결과 저장 및 시각화)
./run_mia_with_save.sh
```

### 3. 결과 시각화

```bash
# 저장된 모든 결과 시각화
python visualize_results.py

# 특정 데이터셋만 시각화
python visualize_results.py --dataset wikitext2
```

## 📁 파일 구조

```
mia/
├── results/                          # 실험 결과 (자동 생성)
│   ├── mia_results_wikitext2_*.json
│   ├── mia_results_wikitext2_*.csv
│   ├── mia_results_imdb_*.json
│   └── ...
├── visualizations/                   # 시각화 이미지 (자동 생성)
│   ├── bar_chart_wikitext2.png
│   ├── radar_chart_wikitext2.png
│   ├── comparison_all_datasets.png
│   └── heatmap_all_datasets.png
└── ...
```

## 📈 시각화 유형

### 1. 바 차트 (Bar Chart)
- 각 공격 방법의 성능 메트릭을 비교
- 메트릭: Accuracy, Precision, Recall, F1

```bash
python visualize_results.py --dataset wikitext2
```

**생성 파일**: `visualizations/bar_chart_wikitext2.png`

### 2. 레이더 차트 (Radar Chart)
- 공격 방법들의 전체적인 성능 프로필을 한눈에 비교
- 4개 메트릭을 동시에 표시

```bash
python visualize_results.py --dataset wikitext2
```

**생성 파일**: `visualizations/radar_chart_wikitext2.png`

### 3. 비교 바 차트 (Comparison Bar Chart)
- 여러 데이터셋의 결과를 한 그래프에 비교
- 데이터셋별 색상으로 구분

```bash
python visualize_results.py
```

**생성 파일**: `visualizations/comparison_all_datasets.png`

### 4. 히트맵 (Heatmap)
- 모든 데이터셋과 공격 방법의 성능을 색상으로 표시
- 높은 값은 녹색, 낮은 값은 빨간색

```bash
python visualize_results.py
```

**생성 파일**: `visualizations/heatmap_all_datasets.png`

## 🔧 사용 예시

### 예시 1: 단일 실험 + 시각화

```bash
# 실험 실행 및 저장
python membership_inference_attack.py --dataset wikitext2 --save

# 시각화
python visualize_results.py --dataset wikitext2
```

### 예시 2: 모든 데이터셋 실험 + 비교

```bash
# 모든 데이터셋 실험
./run_mia_with_save.sh
```

이 스크립트는 자동으로:
1. wikitext2, imdb, agnews 실험 실행
2. 결과를 JSON/CSV로 저장
3. 모든 시각화 생성

### 예시 3: 빠른 테스트 + 시각화

```bash
# 빠른 테스트 (작은 데이터셋)
./quick_visualize.sh
```

## 📊 결과 파일 형식

### JSON 형식
```json
{
  "dataset": "wikitext2",
  "timestamp": "20250120_143025",
  "results": {
    "Threshold (Median)": {
      "Acc": 0.6800,
      "Precision": 0.6800,
      "Recall (TPR)": 0.6800,
      "FPR": 0.3200,
      "F1": 0.6800
    },
    ...
  }
}
```

### CSV 형식
```csv
Attack Method,Accuracy,Precision,Recall (TPR),FPR,F1
Threshold (Median),0.6800,0.6800,0.6800,0.3200,0.6800
Threshold (Percentile70%),0.6020,0.6700,0.4020,0.1980,0.5025
Shadow (Mean),0.6760,0.6818,0.6600,0.3080,0.6707
Shadow (LR),0.6790,0.6876,0.6560,0.2980,0.6714
```

## 🎨 시각화 커스터마이징

`visualize_results.py`를 수정하여:
- 색상 변경
- 폰트 크기 조정
- 그래프 크기 변경
- 새로운 시각화 추가

예시:
```python
# 색상 변경
colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']

# 그래프 크기
fig, axes = plt.subplots(2, 2, figsize=(15, 12))
```

## 🐛 문제 해결

### 한글 폰트 깨짐

Linux 서버에서 한글이 깨지는 경우:

```bash
# NanumGothic 폰트 설치
sudo apt-get install fonts-nanum fonts-nanum-coding

# 폰트 캐시 재생성
fc-cache -fv
```

### matplotlib 관련 오류

```bash
# matplotlib 재설치
pip install --upgrade matplotlib
```

### 결과 파일이 없는 경우

```bash
# 먼저 실험을 실행해야 합니다
python membership_inference_attack.py --dataset wikitext2 --save
```

## 📝 명령어 옵션

### membership_inference_attack.py

```bash
python membership_inference_attack.py [OPTIONS]

옵션:
  --dataset DATASET        데이터셋 선택 (wikitext2, imdb, agnews)
  --save                   결과를 파일로 저장
  --output-dir DIR         결과 저장 디렉토리 (기본값: results)
```

### visualize_results.py

```bash
python visualize_results.py [OPTIONS]

옵션:
  --results-dir DIR        결과 디렉토리 경로 (기본값: results)
  --output-dir DIR         시각화 저장 디렉토리 (기본값: visualizations)
  --dataset DATASET        특정 데이터셋만 시각화 (선택사항)
```

## 🎯 권장 워크플로우

1. **빠른 테스트로 코드 확인**
   ```bash
   ./quick_visualize.sh
   ```

2. **전체 실험 실행**
   ```bash
   ./run_mia_with_save.sh
   ```

3. **결과 분석**
   - `results/` 폴더의 JSON/CSV 확인
   - `visualizations/` 폴더의 그래프 확인

4. **GitHub에 업로드**
   ```bash
   git add results/ visualizations/
   git commit -m "Add experiment results and visualizations"
   git push
   ```

## 📚 참고사항

- 모든 시각화는 300 DPI 고해상도로 저장됩니다
- 결과 파일은 타임스탬프로 구분되어 덮어쓰지 않습니다
- 여러 번 실험한 경우 가장 최근 결과만 시각화됩니다

---

더 자세한 정보는 `README.md`와 `GUIDE.md`를 참고하세요!

