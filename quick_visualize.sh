#!/bin/bash

echo "================================================"
echo "MIA 빠른 테스트 + 시각화"
echo "================================================"
echo ""

# 결과 디렉토리 생성
mkdir -p results
mkdir -p visualizations

echo "[1/2] wikitext2 빠른 테스트 및 결과 저장..."
python quick_mia_test.py --save
echo ""

echo "[2/2] 결과 시각화..."
python visualize_results.py --dataset wikitext2
echo ""

echo "================================================"
echo "완료!"
echo "================================================"
echo ""
echo "결과 파일 위치:"
echo "  - JSON/CSV: results/"
echo "  - 그래프: visualizations/"

