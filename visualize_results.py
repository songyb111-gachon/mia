"""
MIA 실험 결과 시각화
"""

import json
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
import os
import glob
from pathlib import Path

# 한글 폰트 설정 (Linux 환경)
def setup_korean_font():
    """한글 폰트 설정"""
    try:
        # NanumGothic 폰트 경로 찾기
        font_paths = fm.findSystemFonts(fontpaths=None, fontext='ttf')
        nanum_fonts = [f for f in font_paths if 'Nanum' in f or 'nanum' in f]
        
        if nanum_fonts:
            font_path = nanum_fonts[0]
            font_prop = fm.FontProperties(fname=font_path)
            plt.rcParams['font.family'] = font_prop.get_name()
        else:
            # DejaVu Sans 사용 (한글 미지원이지만 fallback)
            plt.rcParams['font.family'] = 'DejaVu Sans'
        
        plt.rcParams['axes.unicode_minus'] = False
    except:
        print("Warning: 한글 폰트를 찾을 수 없습니다. 기본 폰트를 사용합니다.")
        plt.rcParams['font.family'] = 'DejaVu Sans'

setup_korean_font()


def load_results_from_file(filepath):
    """JSON 파일에서 결과 로드"""
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data


def load_all_results(results_dir="results"):
    """results 디렉토리의 모든 결과 파일 로드"""
    if not os.path.exists(results_dir):
        print(f"결과 디렉토리를 찾을 수 없습니다: {results_dir}")
        return {}
    
    json_files = glob.glob(os.path.join(results_dir, "mia_results_*.json"))
    
    if not json_files:
        print(f"결과 파일을 찾을 수 없습니다: {results_dir}")
        return {}
    
    all_results = {}
    for filepath in json_files:
        data = load_results_from_file(filepath)
        dataset = data['dataset']
        if dataset not in all_results:
            all_results[dataset] = []
        all_results[dataset].append(data)
    
    return all_results


def visualize_single_dataset(results_data, save_path=None):
    """단일 데이터셋 결과 시각화"""
    dataset = results_data['dataset']
    results = results_data['results']
    
    # 데이터 준비
    attack_methods = list(results.keys())
    metrics = ['Acc', 'Precision', 'Recall (TPR)', 'F1']
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle(f'MIA Attack Results - {dataset}', fontsize=16, fontweight='bold')
    
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']
    
    for idx, metric in enumerate(metrics):
        ax = axes[idx // 2, idx % 2]
        values = [results[method][metric] for method in attack_methods]
        
        bars = ax.bar(range(len(attack_methods)), values, color=colors, alpha=0.7, edgecolor='black')
        ax.set_ylabel(metric, fontsize=12, fontweight='bold')
        ax.set_title(f'{metric} Comparison', fontsize=13)
        ax.set_xticks(range(len(attack_methods)))
        ax.set_xticklabels(attack_methods, rotation=45, ha='right')
        ax.set_ylim(0, 1.0)
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        
        # 값 표시
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{value:.3f}',
                   ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"그래프 저장: {save_path}")
    
    plt.show()


def visualize_comparison_all_datasets(all_results, save_path=None):
    """모든 데이터셋 비교 시각화"""
    # 최신 결과만 사용
    datasets = {}
    for dataset_name, results_list in all_results.items():
        # 가장 최근 결과 선택
        datasets[dataset_name] = results_list[-1]['results']
    
    if not datasets:
        print("비교할 데이터가 없습니다.")
        return
    
    metrics = ['Acc', 'Precision', 'Recall (TPR)', 'FPR', 'F1']
    attack_methods = list(next(iter(datasets.values())).keys())
    
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    fig.suptitle('MIA Attack Results - All Datasets Comparison', fontsize=16, fontweight='bold')
    
    dataset_names = list(datasets.keys())
    x = np.arange(len(attack_methods))
    width = 0.25
    
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6']
    
    for idx, metric in enumerate(metrics):
        ax = axes[idx // 3, idx % 3]
        
        for i, dataset_name in enumerate(dataset_names):
            values = [datasets[dataset_name][method][metric] for method in attack_methods]
            offset = width * (i - len(dataset_names)/2 + 0.5)
            bars = ax.bar(x + offset, values, width, label=dataset_name, alpha=0.8)
        
        ax.set_ylabel(metric, fontsize=11, fontweight='bold')
        ax.set_title(f'{metric}', fontsize=12)
        ax.set_xticks(x)
        ax.set_xticklabels(attack_methods, rotation=45, ha='right', fontsize=9)
        ax.legend(fontsize=9)
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.set_ylim(0, 1.0)
    
    # 마지막 subplot 제거 (5개 메트릭만 사용)
    fig.delaxes(axes[1, 2])
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"비교 그래프 저장: {save_path}")
    
    plt.show()


def visualize_heatmap(all_results, save_path=None):
    """히트맵으로 모든 결과 시각화"""
    # 최신 결과만 사용
    datasets = {}
    for dataset_name, results_list in all_results.items():
        datasets[dataset_name] = results_list[-1]['results']
    
    if not datasets:
        print("비교할 데이터가 없습니다.")
        return
    
    attack_methods = list(next(iter(datasets.values())).keys())
    dataset_names = list(datasets.keys())
    metrics = ['Acc', 'Precision', 'Recall (TPR)', 'FPR', 'F1']
    
    fig, axes = plt.subplots(1, len(metrics), figsize=(20, 5))
    fig.suptitle('MIA Attack Results Heatmap', fontsize=16, fontweight='bold')
    
    for idx, metric in enumerate(metrics):
        ax = axes[idx]
        
        # 데이터 준비
        data = []
        for dataset_name in dataset_names:
            row = [datasets[dataset_name][method][metric] for method in attack_methods]
            data.append(row)
        
        data = np.array(data)
        
        # 히트맵 그리기
        im = ax.imshow(data, cmap='RdYlGn', aspect='auto', vmin=0, vmax=1)
        
        # 축 설정
        ax.set_xticks(np.arange(len(attack_methods)))
        ax.set_yticks(np.arange(len(dataset_names)))
        ax.set_xticklabels(attack_methods, rotation=45, ha='right', fontsize=9)
        ax.set_yticklabels(dataset_names, fontsize=10)
        ax.set_title(metric, fontsize=12, fontweight='bold')
        
        # 값 표시
        for i in range(len(dataset_names)):
            for j in range(len(attack_methods)):
                text = ax.text(j, i, f'{data[i, j]:.3f}',
                             ha="center", va="center", color="black", fontsize=8, fontweight='bold')
        
        # 컬러바
        plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"히트맵 저장: {save_path}")
    
    plt.show()


def visualize_radar_chart(results_data, save_path=None):
    """레이더 차트로 공격 방법 비교"""
    dataset = results_data['dataset']
    results = results_data['results']
    
    attack_methods = list(results.keys())
    metrics = ['Acc', 'Precision', 'Recall (TPR)', 'F1']
    
    # 각도 계산
    angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
    angles += angles[:1]  # 원을 완성하기 위해
    
    fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
    
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']
    
    for idx, method in enumerate(attack_methods):
        values = [results[method][metric] for metric in metrics]
        values += values[:1]  # 원을 완성하기 위해
        
        ax.plot(angles, values, 'o-', linewidth=2, label=method, color=colors[idx])
        ax.fill(angles, values, alpha=0.15, color=colors[idx])
    
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(metrics, fontsize=11)
    ax.set_ylim(0, 1)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticklabels(['0.2', '0.4', '0.6', '0.8', '1.0'], fontsize=9)
    ax.grid(True, linestyle='--', alpha=0.7)
    
    plt.title(f'MIA Attack Methods Comparison - {dataset}', 
             fontsize=14, fontweight='bold', pad=20)
    plt.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=10)
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"레이더 차트 저장: {save_path}")
    
    plt.show()


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="MIA 실험 결과 시각화")
    parser.add_argument("--results-dir", type=str, default="results",
                       help="결과 디렉토리 경로")
    parser.add_argument("--output-dir", type=str, default="visualizations",
                       help="시각화 저장 디렉토리")
    parser.add_argument("--dataset", type=str, default=None,
                       help="특정 데이터셋만 시각화 (선택사항)")
    
    args = parser.parse_args()
    
    # 출력 디렉토리 생성
    os.makedirs(args.output_dir, exist_ok=True)
    
    # 결과 로드
    all_results = load_all_results(args.results_dir)
    
    if not all_results:
        print("시각화할 결과가 없습니다.")
        print(f"먼저 다음 명령어로 실험을 실행하세요:")
        print(f"  python membership_inference_attack.py --dataset wikitext2 --save")
        return
    
    print(f"로드된 데이터셋: {list(all_results.keys())}")
    
    # 특정 데이터셋 시각화
    if args.dataset and args.dataset in all_results:
        latest_result = all_results[args.dataset][-1]
        
        print(f"\n{args.dataset} 데이터셋 시각화 중...")
        
        # 바 차트
        save_path = os.path.join(args.output_dir, f"bar_chart_{args.dataset}.png")
        visualize_single_dataset(latest_result, save_path)
        
        # 레이더 차트
        save_path = os.path.join(args.output_dir, f"radar_chart_{args.dataset}.png")
        visualize_radar_chart(latest_result, save_path)
    
    # 모든 데이터셋 비교
    elif len(all_results) > 1:
        print("\n모든 데이터셋 비교 시각화 중...")
        
        # 비교 바 차트
        save_path = os.path.join(args.output_dir, "comparison_all_datasets.png")
        visualize_comparison_all_datasets(all_results, save_path)
        
        # 히트맵
        save_path = os.path.join(args.output_dir, "heatmap_all_datasets.png")
        visualize_heatmap(all_results, save_path)
    
    # 단일 데이터셋만 있는 경우
    else:
        dataset_name = list(all_results.keys())[0]
        latest_result = all_results[dataset_name][-1]
        
        print(f"\n{dataset_name} 데이터셋 시각화 중...")
        
        # 바 차트
        save_path = os.path.join(args.output_dir, f"bar_chart_{dataset_name}.png")
        visualize_single_dataset(latest_result, save_path)
        
        # 레이더 차트
        save_path = os.path.join(args.output_dir, f"radar_chart_{dataset_name}.png")
        visualize_radar_chart(latest_result, save_path)
    
    print("\n시각화 완료!")


if __name__ == "__main__":
    main()

