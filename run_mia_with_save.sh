#!/bin/bash

echo "================================================"
echo "Membership Inference Attack (MIA) 실습"
echo "결과 저장 및 시각화 포함"
echo "================================================"
echo ""

# 결과 디렉토리 생성
mkdir -p results
mkdir -p visualizations

echo "[1/4] wikitext2 데이터셋으로 실험 실행 및 저장..."
python membership_inference_attack.py --dataset wikitext2 --save
echo ""
echo ""

echo "[2/4] imdb 데이터셋으로 실험 실행 및 저장..."
python membership_inference_attack.py --dataset imdb --save
echo ""
echo ""

echo "[3/4] agnews 데이터셋으로 실험 실행 및 저장..."
python membership_inference_attack.py --dataset agnews --save
echo ""
echo ""

echo "[4/4] 결과 시각화 중..."
python visualize_results.py
echo ""

echo "================================================"
echo "모든 실험 및 시각화 완료!"
echo "================================================"
echo ""
echo "결과 파일 위치:"
echo "  - JSON/CSV: results/"
echo "  - 그래프: visualizations/"

