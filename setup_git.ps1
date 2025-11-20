# Git 저장소 설정 및 GitHub 푸시

Write-Host "================================================"
Write-Host "Git 저장소 설정 및 GitHub 푸시"
Write-Host "================================================"
Write-Host ""

# Git 초기화
Write-Host "[1/6] Git 저장소 초기화..."
git init

# README.md 확인
Write-Host "[2/6] README.md 확인..."
if (!(Test-Path "README.md")) {
    Write-Host "README.md 파일이 없습니다!" -ForegroundColor Red
    exit 1
}

# 파일 추가
Write-Host "[3/6] 파일 추가..."
git add .

# 커밋
Write-Host "[4/6] 첫 커밋 생성..."
git commit -m "first commit"

# 메인 브랜치로 변경
Write-Host "[5/6] 브랜치를 main으로 변경..."
git branch -M main

# 원격 저장소 추가
Write-Host "[6/6] 원격 저장소 추가 및 푸시..."
git remote add origin git@github.com:songyb111-gachon/mia.git
git push -u origin main

Write-Host ""
Write-Host "================================================"
Write-Host "GitHub 푸시 완료!"
Write-Host "================================================"

