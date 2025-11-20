#!/bin/bash

echo "================================================"
echo "Git 저장소 설정 및 GitHub 푸시"
echo "================================================"
echo ""

# Git 초기화
echo "[1/6] Git 저장소 초기화..."
git init

# README.md 확인
echo "[2/6] README.md 확인..."
if [ ! -f "README.md" ]; then
    echo "README.md 파일이 없습니다!"
    exit 1
fi

# 파일 추가
echo "[3/6] 파일 추가..."
git add .

# 커밋
echo "[4/6] 첫 커밋 생성..."
git commit -m "first commit"

# 메인 브랜치로 변경
echo "[5/6] 브랜치를 main으로 변경..."
git branch -M main

# 원격 저장소 추가
echo "[6/6] 원격 저장소 추가 및 푸시..."
git remote add origin git@github.com:songyb111-gachon/mia.git
git push -u origin main

echo ""
echo "================================================"
echo "GitHub 푸시 완료!"
echo "================================================"

