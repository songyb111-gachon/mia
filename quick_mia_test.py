"""
MIA 빠른 테스트 스크립트
- 작은 데이터셋으로 빠르게 동작 확인
- 각 split당 100개 샘플만 사용
"""

import sys
from membership_inference_attack import MembershipInferenceAttack, run_experiment

def quick_test():
    """
    빠른 테스트 실행 (작은 데이터셋)
    """
    print("\n" + "="*60)
    print("빠른 MIA 테스트 (각 split당 100개 샘플)")
    print("="*60 + "\n")
    
    # MIA 객체 생성
    mia = MembershipInferenceAttack()
    
    # 작은 데이터로 테스트
    print("wikitext2 데이터셋 로드 중...")
    data = mia.load_and_split_data(
        "wikitext2",
        target_train_size=100,
        target_test_size=100,
        shadow_train_size=100,
        shadow_test_size=100
    )
    
    # Target 모델 학습 (1 epoch만)
    print("\nTarget 모델 학습 중 (1 epoch)...")
    target_model = mia.train_model(data["target_train"], model_type="target", epochs=1)
    
    # Shadow 모델 학습 (1 epoch만)
    print("\nShadow 모델 학습 중 (1 epoch)...")
    shadow_model = mia.train_model(data["shadow_train"], model_type="shadow", epochs=1)
    
    # 공격 테스트
    print("\n" + "="*60)
    print("공격 테스트")
    print("="*60)
    
    results = {}
    
    # 1. Threshold (Median)
    print("\n[1/4] Threshold (Median) 공격...")
    results["Threshold (Median)"] = mia.confidence_threshold_attack(
        target_model, data["target_train"], data["target_test"], method="median"
    )
    
    # 2. Threshold (Percentile 70%)
    print("\n[2/4] Threshold (Percentile70%) 공격...")
    results["Threshold (Percentile70%)"] = mia.confidence_threshold_attack(
        target_model, data["target_train"], data["target_test"], method="percentile70"
    )
    
    # 3. Shadow (Mean)
    print("\n[3/4] Shadow (Mean) 공격...")
    results["Shadow (Mean)"] = mia.shadow_mean_attack(
        target_model, shadow_model, 
        data["target_train"], data["target_test"],
        data["shadow_train"], data["shadow_test"]
    )
    
    # 4. Shadow (LR)
    print("\n[4/4] Shadow (LR) 공격...")
    results["Shadow (LR)"] = mia.shadow_lr_attack(
        target_model, shadow_model,
        data["target_train"], data["target_test"],
        data["shadow_train"], data["shadow_test"]
    )
    
    # 최종 결과 요약
    print(f"\n{'='*60}")
    print(f"빠른 테스트 결과 요약")
    print(f"{'='*60}")
    print(f"{'공격방법':<30s} {'Acc':>8s} {'Precision':>10s} {'Recall':>8s} {'FPR':>8s} {'F1':>8s}")
    print("-"*80)
    
    for attack_name, metrics in results.items():
        print(f"{attack_name:<30s} "
              f"{metrics['Acc']:>8.4f} "
              f"{metrics['Precision']:>10.4f} "
              f"{metrics['Recall (TPR)']:>8.4f} "
              f"{metrics['FPR']:>8.4f} "
              f"{metrics['F1']:>8.4f}")
    
    print("\n" + "="*60)
    print("빠른 테스트 완료!")
    print("전체 실험을 실행하려면: python membership_inference_attack.py --dataset wikitext2")
    print("="*60 + "\n")


if __name__ == "__main__":
    import argparse
    from membership_inference_attack import save_results
    
    parser = argparse.ArgumentParser(description="MIA 빠른 테스트")
    parser.add_argument("--save", action="store_true",
                       help="결과를 파일로 저장")
    parser.add_argument("--output-dir", type=str, default="results",
                       help="결과 저장 디렉토리")
    
    args = parser.parse_args()
    
    # 테스트 실행 (결과 반환하도록 수정)
    results = quick_test_with_return()
    
    # 결과 저장
    if args.save and results:
        save_results(results, "wikitext2_quick", args.output_dir)


def quick_test_with_return():
    """
    빠른 테스트 실행 및 결과 반환
    """
    print("\n" + "="*60)
    print("빠른 MIA 테스트 (각 split당 100개 샘플)")
    print("="*60 + "\n")
    
    # MIA 객체 생성
    from membership_inference_attack import MembershipInferenceAttack
    mia = MembershipInferenceAttack()
    
    # 작은 데이터로 테스트
    print("wikitext2 데이터셋 로드 중...")
    data = mia.load_and_split_data(
        "wikitext2",
        target_train_size=100,
        target_test_size=100,
        shadow_train_size=100,
        shadow_test_size=100
    )
    
    # Target 모델 학습 (1 epoch만)
    print("\nTarget 모델 학습 중 (1 epoch)...")
    target_model = mia.train_model(data["target_train"], model_type="target", epochs=1)
    
    # Shadow 모델 학습 (1 epoch만)
    print("\nShadow 모델 학습 중 (1 epoch)...")
    shadow_model = mia.train_model(data["shadow_train"], model_type="shadow", epochs=1)
    
    # 공격 테스트
    print("\n" + "="*60)
    print("공격 테스트")
    print("="*60)
    
    results = {}
    
    # 1. Threshold (Median)
    print("\n[1/4] Threshold (Median) 공격...")
    results["Threshold (Median)"] = mia.confidence_threshold_attack(
        target_model, data["target_train"], data["target_test"], method="median"
    )
    
    # 2. Threshold (Percentile 70%)
    print("\n[2/4] Threshold (Percentile70%) 공격...")
    results["Threshold (Percentile70%)"] = mia.confidence_threshold_attack(
        target_model, data["target_train"], data["target_test"], method="percentile70"
    )
    
    # 3. Shadow (Mean)
    print("\n[3/4] Shadow (Mean) 공격...")
    results["Shadow (Mean)"] = mia.shadow_mean_attack(
        target_model, shadow_model, 
        data["target_train"], data["target_test"],
        data["shadow_train"], data["shadow_test"]
    )
    
    # 4. Shadow (LR)
    print("\n[4/4] Shadow (LR) 공격...")
    results["Shadow (LR)"] = mia.shadow_lr_attack(
        target_model, shadow_model,
        data["target_train"], data["target_test"],
        data["shadow_train"], data["shadow_test"]
    )
    
    # 최종 결과 요약
    print(f"\n{'='*60}")
    print(f"빠른 테스트 결과 요약")
    print(f"{'='*60}")
    print(f"{'공격방법':<30s} {'Acc':>8s} {'Precision':>10s} {'Recall':>8s} {'FPR':>8s} {'F1':>8s}")
    print("-"*80)
    
    for attack_name, metrics in results.items():
        print(f"{attack_name:<30s} "
              f"{metrics['Acc']:>8.4f} "
              f"{metrics['Precision']:>10.4f} "
              f"{metrics['Recall (TPR)']:>8.4f} "
              f"{metrics['FPR']:>8.4f} "
              f"{metrics['F1']:>8.4f}")
    
    print("\n" + "="*60)
    print("빠른 테스트 완료!")
    print("전체 실험을 실행하려면: python membership_inference_attack.py --dataset wikitext2")
    print("="*60 + "\n")
    
    return results

