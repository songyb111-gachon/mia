#!/bin/bash

echo "================================================"
echo "Membership Inference Attack (MIA) 실습"
echo "================================================"
echo ""

echo "[1/3] wikitext2 데이터셋으로 실험 실행..."
python membership_inference_attack.py --dataset wikitext2
echo ""
echo ""

echo "[2/3] imdb 데이터셋으로 실험 실행..."
python membership_inference_attack.py --dataset imdb
echo ""
echo ""

echo "[3/3] agnews 데이터셋으로 실험 실행..."
python membership_inference_attack.py --dataset agnews
echo ""
echo ""

echo "================================================"
echo "모든 실험 완료!"
echo "================================================"

