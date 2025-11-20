# MIA 실습 - 리눅스 서버 실행 가이드

## 🐧 리눅스 환경 설정

### 1단계: 패키지 설치

```bash
# pip 업그레이드
pip install --upgrade pip

# 필요한 패키지 설치
pip install -r requirements.txt
```

### 2단계: 실행 권한 부여

```bash
# 모든 쉘 스크립트에 실행 권한 부여
chmod +x quick_mia_test.sh
chmod +x run_mia.sh
```

## 🚀 실행 방법

### 옵션 1: 빠른 테스트 (권장 - 처음 실행)

```bash
./quick_mia_test.sh
```

**특징:**
- 각 split당 100개 샘플
- 1 epoch 학습
- 약 5-10분 소요 (GPU 기준)
- 코드 동작 확인용

### 옵션 2: 단일 데이터셋 전체 실험 (wikitext2)

```bash
python membership_inference_attack.py --dataset wikitext2
```

**특징:**
- 각 split당 500개 샘플
- 3 epoch 학습
- 약 15-20분 소요 (GPU 기준)

### 옵션 3: 모든 데이터셋 실험

```bash
./run_mia.sh
```

**특징:**
- wikitext2, imdb, agnews 모두 실행
- 약 45-60분 소요 (GPU 기준)

### 옵션 4: 수동 실행 (특정 데이터셋 선택)

```bash
# wikitext2
python membership_inference_attack.py --dataset wikitext2

# imdb
python membership_inference_attack.py --dataset imdb

# agnews
python membership_inference_attack.py --dataset agnews
```

## 🖥️ 백그라운드 실행

서버에서 SSH 연결이 끊겨도 계속 실행되도록 하려면:

### nohup 사용

```bash
# 빠른 테스트
nohup python quick_mia_test.py > mia_quick_test.log 2>&1 &

# 전체 실험
nohup python membership_inference_attack.py --dataset wikitext2 > mia_wikitext2.log 2>&1 &

# 모든 데이터셋
nohup ./run_mia.sh > mia_all.log 2>&1 &

# 실행 상태 확인
tail -f mia_wikitext2.log

# 프로세스 확인
ps aux | grep membership_inference
```

### tmux 사용 (권장)

```bash
# tmux 세션 생성
tmux new -s mia

# 실험 실행
./quick_mia_test.sh

# tmux에서 빠져나오기 (실험은 계속 실행됨)
# Ctrl+B, 그다음 D

# tmux 세션 다시 붙기
tmux attach -t mia

# tmux 세션 목록 확인
tmux ls
```

### screen 사용

```bash
# screen 세션 생성
screen -S mia

# 실험 실행
./run_mia.sh

# screen에서 빠져나오기
# Ctrl+A, 그다음 D

# screen 세션 다시 붙기
screen -r mia
```

## 📊 결과 확인

실험이 완료되면 터미널에 다음과 같은 형식으로 결과가 출력됩니다:

```
============================================================
최종 결과 요약 (wikitext2)
============================================================
공격방법                          Acc  Precision  Recall      FPR       F1
--------------------------------------------------------------------------------
Threshold (Median)              0.7063    0.9275  0.5861  0.1736  0.7183
Threshold (Percentile70%)       0.6333    0.9380  0.3556  0.0891  0.5157
Shadow (Mean)                   0.7366    0.8882  0.9044  0.4313  0.8963
Shadow (LR)                     0.7377    0.8890  0.9025  0.4272  0.8957
```

## 💾 로그 파일 관리

```bash
# 로그 파일 실시간 모니터링
tail -f mia_wikitext2.log

# 로그 파일에서 결과만 추출
grep -A 10 "최종 결과 요약" mia_wikitext2.log

# 로그 파일 크기 확인
du -h *.log
```

## ⚙️ GPU 설정 확인

```bash
# CUDA 사용 가능 여부 확인
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
python -c "import torch; print(f'CUDA device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"N/A\"}')"

# GPU 사용량 모니터링
watch -n 1 nvidia-smi

# 또는
nvidia-smi -l 1
```

## 🔧 문제 해결

### CUDA Out of Memory

코드를 수정하여 배치 크기를 줄입니다:

```bash
# membership_inference_attack.py 파일에서
# per_device_train_batch_size=8 → 4 또는 2로 변경
```

또는 환경변수로 GPU 메모리 제한:

```bash
export PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512
python membership_inference_attack.py --dataset wikitext2
```

### 특정 GPU 지정

```bash
# GPU 0번 사용
CUDA_VISIBLE_DEVICES=0 python membership_inference_attack.py --dataset wikitext2

# GPU 1번 사용
CUDA_VISIBLE_DEVICES=1 python membership_inference_attack.py --dataset wikitext2

# CPU만 사용
CUDA_VISIBLE_DEVICES="" python membership_inference_attack.py --dataset wikitext2
```

### 느린 다운로드 속도

Hugging Face 캐시 디렉토리를 확인하고 필요시 변경:

```bash
# 기본 캐시 위치 확인
echo $HF_HOME

# 캐시 디렉토리 변경 (충분한 공간이 있는 곳으로)
export HF_HOME=/path/to/large/storage/.cache/huggingface
python membership_inference_attack.py --dataset wikitext2
```

### 패키지 버전 충돌

```bash
# 가상환경 생성 (권장)
python -m venv mia_env
source mia_env/bin/activate

# 패키지 설치
pip install -r requirements.txt

# 실험 실행
./quick_mia_test.sh
```

## 📈 성능 최적화

### 멀티 GPU 사용

```python
# 여러 GPU를 사용하려면 training_args에 추가:
# training_args = TrainingArguments(
#     ...
#     local_rank=-1,  # 분산 학습 활성화
# )
```

### 데이터 로더 워커 수 조정

```bash
# 환경변수 설정
export TOKENIZERS_PARALLELISM=true
python membership_inference_attack.py --dataset wikitext2
```

## 📝 체크리스트

실행 전 확인사항:

- [ ] Python 3.8 이상 설치
- [ ] pip 패키지 설치 완료 (`pip install -r requirements.txt`)
- [ ] GPU 사용 가능 여부 확인 (선택사항)
- [ ] 충분한 디스크 공간 (최소 10GB)
- [ ] 실행 권한 부여 (`chmod +x *.sh`)
- [ ] 네트워크 연결 (모델 및 데이터셋 다운로드용)

## 📚 참고 명령어

```bash
# Python 버전 확인
python --version

# 설치된 패키지 확인
pip list | grep -E "torch|transformers|datasets|scikit-learn"

# 디스크 공간 확인
df -h

# 메모리 사용량 확인
free -h

# CPU 정보
lscpu | grep "Model name"
```

## 🎯 권장 실행 순서

1. **환경 설정 및 확인**
   ```bash
   python --version
   pip install -r requirements.txt
   python -c "import torch; print(torch.cuda.is_available())"
   ```

2. **실행 권한 부여**
   ```bash
   chmod +x *.sh
   ```

3. **빠른 테스트**
   ```bash
   ./quick_mia_test.sh
   ```

4. **전체 실험 (백그라운드)**
   ```bash
   tmux new -s mia
   ./run_mia.sh
   # Ctrl+B, D로 detach
   ```

5. **결과 확인**
   ```bash
   tmux attach -t mia
   ```

---

문제가 발생하면 로그 파일을 확인하거나 `python -c "import torch; print(torch.cuda.is_available())"` 명령으로 환경을 점검하세요!

