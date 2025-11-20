"""
Membership Inference Attack (MIA) 실습
- Target model: distilgpt2
- Dataset: wikitext2, imdb, agnews
- Confidence 기반 MIA와 Shadow 모델 기반 MIA 구현
"""

import torch
import numpy as np
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM,
    AutoModelForSequenceClassification,
    Trainer, 
    TrainingArguments,
    DataCollatorWithPadding
)
from datasets import load_dataset
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import warnings
import json
import csv
from datetime import datetime
import os
warnings.filterwarnings('ignore')

# 시드 설정
torch.manual_seed(42)
np.random.seed(42)

class MembershipInferenceAttack:
    def __init__(self, model_name="distilgpt2", max_length=128):
        self.model_name = model_name
        self.max_length = max_length
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"사용 디바이스: {self.device}")
        
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
    
    def load_and_split_data(self, dataset_name, target_train_size=500, target_test_size=500,
                            shadow_train_size=500, shadow_test_size=500):
        """
        데이터셋을 Target 모델용과 Shadow 모델용으로 분할
        """
        print(f"\n{'='*60}")
        print(f"데이터셋 로드 중: {dataset_name}")
        print(f"{'='*60}")
        
        if dataset_name == "wikitext2":
            dataset = load_dataset("wikitext", "wikitext-2-raw-v1")
            # 빈 텍스트 제거
            train_data = [text for text in dataset["train"]["text"] if text.strip()]
            test_data = [text for text in dataset["test"]["text"] if text.strip()]
            text_key = None
            
        elif dataset_name == "imdb":
            dataset = load_dataset("imdb")
            train_data = dataset["train"]["text"]
            test_data = dataset["test"]["text"]
            text_key = "text"
            
        elif dataset_name == "agnews":
            dataset = load_dataset("ag_news")
            train_data = dataset["train"]["text"]
            test_data = dataset["test"]["text"]
            text_key = "text"
        
        else:
            raise ValueError(f"지원하지 않는 데이터셋: {dataset_name}")
        
        # 데이터 샘플링
        total_needed = target_train_size + target_test_size + shadow_train_size + shadow_test_size
        
        # train_data에서 샘플링
        available_train = len(train_data)
        if available_train < total_needed:
            print(f"경고: 필요한 데이터({total_needed})가 가용 데이터({available_train})보다 많습니다.")
        
        # 인덱스 무작위 섞기
        indices = np.random.permutation(len(train_data))[:total_needed]
        
        # Target 모델용 데이터
        target_train_indices = indices[:target_train_size]
        target_test_indices = indices[target_train_size:target_train_size+target_test_size]
        
        # Shadow 모델용 데이터
        shadow_train_indices = indices[target_train_size+target_test_size:
                                      target_train_size+target_test_size+shadow_train_size]
        shadow_test_indices = indices[target_train_size+target_test_size+shadow_train_size:
                                     target_train_size+target_test_size+shadow_train_size+shadow_test_size]
        
        data = {
            "target_train": [train_data[i] for i in target_train_indices],
            "target_test": [train_data[i] for i in target_test_indices],
            "shadow_train": [train_data[i] for i in shadow_train_indices],
            "shadow_test": [train_data[i] for i in shadow_test_indices],
        }
        
        print(f"Target 모델 - Train: {len(data['target_train'])}, Test: {len(data['target_test'])}")
        print(f"Shadow 모델 - Train: {len(data['shadow_train'])}, Test: {len(data['shadow_test'])}")
        
        return data
    
    def tokenize_data(self, texts):
        """텍스트 토크나이징"""
        encodings = self.tokenizer(
            texts,
            truncation=True,
            padding=True,
            max_length=self.max_length,
            return_tensors="pt"
        )
        return encodings
    
    def train_model(self, train_texts, model_type="target", epochs=3):
        """
        모델 학습
        """
        print(f"\n{model_type.upper()} 모델 학습 중...")
        
        # 모델 초기화
        model = AutoModelForCausalLM.from_pretrained(self.model_name)
        model.to(self.device)
        
        # 토크나이징
        train_encodings = self.tokenize_data(train_texts)
        
        # Dataset 클래스
        class TextDataset(torch.utils.data.Dataset):
            def __init__(self, encodings):
                self.encodings = encodings
            
            def __len__(self):
                return len(self.encodings["input_ids"])
            
            def __getitem__(self, idx):
                item = {key: val[idx] for key, val in self.encodings.items()}
                item["labels"] = item["input_ids"].clone()
                return item
        
        train_dataset = TextDataset(train_encodings)
        
        # 학습 설정
        training_args = TrainingArguments(
            output_dir=f"./results_{model_type}",
            num_train_epochs=epochs,
            per_device_train_batch_size=8,
            save_strategy="no",
            logging_steps=50,
            learning_rate=5e-5,
            warmup_steps=100,
            weight_decay=0.01,
            logging_dir=f"./logs_{model_type}",
            report_to="none",
        )
        
        trainer = Trainer(
            model=model,
            args=training_args,
            train_dataset=train_dataset,
        )
        
        trainer.train()
        print(f"{model_type.upper()} 모델 학습 완료!")
        
        return model
    
    def compute_confidence_scores(self, model, texts):
        """
        주어진 텍스트에 대한 confidence score 계산
        Confidence score = average token-level perplexity의 역수
        """
        model.eval()
        scores = []
        
        with torch.no_grad():
            for text in texts:
                encoding = self.tokenizer(
                    text,
                    truncation=True,
                    max_length=self.max_length,
                    return_tensors="pt"
                ).to(self.device)
                
                outputs = model(**encoding, labels=encoding["input_ids"])
                loss = outputs.loss.item()
                
                # Loss가 낮을수록 confidence가 높음 (negative loss 사용)
                confidence = -loss
                scores.append(confidence)
        
        return np.array(scores)
    
    def confidence_threshold_attack(self, target_model, target_train, target_test, method="median"):
        """
        Confidence 기반 Threshold 공격
        method: "median" or "percentile70"
        """
        print(f"\n{'='*60}")
        print(f"Confidence 기반 공격 - {method.upper()}")
        print(f"{'='*60}")
        
        # Member와 Non-member 데이터 준비
        all_texts = target_train + target_test
        true_labels = np.array([1]*len(target_train) + [0]*len(target_test))  # 1: member, 0: non-member
        
        # Confidence scores 계산
        print("Confidence scores 계산 중...")
        all_scores = self.compute_confidence_scores(target_model, all_texts)
        
        # Threshold 결정
        if method == "median":
            threshold = np.median(all_scores)
        elif method == "percentile70":
            threshold = np.percentile(all_scores, 70)
        else:
            raise ValueError(f"지원하지 않는 방법: {method}")
        
        print(f"Threshold: {threshold:.4f}")
        
        # 예측: score > threshold → member (1)
        predictions = (all_scores > threshold).astype(int)
        
        # 평가
        return self.evaluate_attack(true_labels, predictions)
    
    def shadow_mean_attack(self, target_model, shadow_model, target_train, target_test, 
                          shadow_train, shadow_test):
        """
        Shadow 모델 기반 Mean Threshold 공격
        """
        print(f"\n{'='*60}")
        print(f"Shadow 모델 기반 공격 - MEAN")
        print(f"{'='*60}")
        
        # Shadow 모델에서 member와 non-member의 평균 계산
        print("Shadow 모델의 confidence scores 계산 중...")
        shadow_member_scores = self.compute_confidence_scores(shadow_model, shadow_train)
        shadow_nonmember_scores = self.compute_confidence_scores(shadow_model, shadow_test)
        
        member_mean = np.mean(shadow_member_scores)
        nonmember_mean = np.mean(shadow_nonmember_scores)
        
        # Threshold = 두 평균의 중간값
        threshold = (member_mean + nonmember_mean) / 2
        print(f"Member 평균: {member_mean:.4f}")
        print(f"Non-member 평균: {nonmember_mean:.4f}")
        print(f"Threshold: {threshold:.4f}")
        
        # Target 모델에 공격
        print("Target 모델 공격 중...")
        all_texts = target_train + target_test
        true_labels = np.array([1]*len(target_train) + [0]*len(target_test))
        
        all_scores = self.compute_confidence_scores(target_model, all_texts)
        predictions = (all_scores > threshold).astype(int)
        
        return self.evaluate_attack(true_labels, predictions)
    
    def shadow_lr_attack(self, target_model, shadow_model, target_train, target_test,
                        shadow_train, shadow_test):
        """
        Shadow 모델 기반 Logistic Regression 공격
        """
        print(f"\n{'='*60}")
        print(f"Shadow 모델 기반 공격 - LOGISTIC REGRESSION")
        print(f"{'='*60}")
        
        # Shadow 모델로 학습 데이터 생성
        print("Shadow 모델의 confidence scores 계산 중...")
        shadow_member_scores = self.compute_confidence_scores(shadow_model, shadow_train)
        shadow_nonmember_scores = self.compute_confidence_scores(shadow_model, shadow_test)
        
        X_train = np.concatenate([shadow_member_scores, shadow_nonmember_scores]).reshape(-1, 1)
        y_train = np.array([1]*len(shadow_member_scores) + [0]*len(shadow_nonmember_scores))
        
        # Logistic Regression 학습
        print("Logistic Regression 모델 학습 중...")
        lr_model = LogisticRegression(random_state=42, max_iter=1000)
        lr_model.fit(X_train, y_train)
        
        # Target 모델에 공격
        print("Target 모델 공격 중...")
        all_texts = target_train + target_test
        true_labels = np.array([1]*len(target_train) + [0]*len(target_test))
        
        all_scores = self.compute_confidence_scores(target_model, all_texts)
        X_test = all_scores.reshape(-1, 1)
        predictions = lr_model.predict(X_test)
        
        return self.evaluate_attack(true_labels, predictions)
    
    def evaluate_attack(self, true_labels, predictions):
        """
        공격 성능 평가
        """
        acc = accuracy_score(true_labels, predictions)
        precision = precision_score(true_labels, predictions, zero_division=0)
        recall = recall_score(true_labels, predictions, zero_division=0)  # TPR
        
        # FPR 계산: 실제 False(non-member) 중에서 True로 예측한 비율
        tn_mask = (true_labels == 0)
        if tn_mask.sum() > 0:
            fpr = (predictions[tn_mask] == 1).sum() / tn_mask.sum()
        else:
            fpr = 0.0
        
        f1 = f1_score(true_labels, predictions, zero_division=0)
        
        results = {
            "Acc": acc,
            "Precision": precision,
            "Recall (TPR)": recall,
            "FPR": fpr,
            "F1": f1
        }
        
        print("\n결과:")
        for metric, value in results.items():
            print(f"  {metric:15s}: {value:.4f}")
        
        return results


def run_experiment(dataset_name="wikitext2"):
    """
    전체 실험 실행
    """
    print(f"\n{'#'*60}")
    print(f"# MIA 실습 시작: {dataset_name}")
    print(f"{'#'*60}")
    
    # MIA 객체 생성
    mia = MembershipInferenceAttack()
    
    # 데이터 로드 및 분할
    data = mia.load_and_split_data(dataset_name)
    
    # Target 모델 학습
    target_model = mia.train_model(data["target_train"], model_type="target", epochs=3)
    
    # Shadow 모델 학습
    shadow_model = mia.train_model(data["shadow_train"], model_type="shadow", epochs=3)
    
    # 공격 실행
    results = {}
    
    # 1. Threshold (Median)
    results["Threshold (Median)"] = mia.confidence_threshold_attack(
        target_model, data["target_train"], data["target_test"], method="median"
    )
    
    # 2. Threshold (Percentile 70%)
    results["Threshold (Percentile70%)"] = mia.confidence_threshold_attack(
        target_model, data["target_train"], data["target_test"], method="percentile70"
    )
    
    # 3. Shadow (Mean)
    results["Shadow (Mean)"] = mia.shadow_mean_attack(
        target_model, shadow_model, 
        data["target_train"], data["target_test"],
        data["shadow_train"], data["shadow_test"]
    )
    
    # 4. Shadow (LR)
    results["Shadow (LR)"] = mia.shadow_lr_attack(
        target_model, shadow_model,
        data["target_train"], data["target_test"],
        data["shadow_train"], data["shadow_test"]
    )
    
    # 최종 결과 요약
    print(f"\n{'='*60}")
    print(f"최종 결과 요약 ({dataset_name})")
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
    
    return results


def save_results(results, dataset_name, output_dir="results"):
    """
    결과를 JSON과 CSV로 저장
    """
    # 출력 디렉토리 생성
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # JSON 저장
    json_path = os.path.join(output_dir, f"mia_results_{dataset_name}_{timestamp}.json")
    result_with_meta = {
        "dataset": dataset_name,
        "timestamp": timestamp,
        "results": results
    }
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(result_with_meta, f, indent=2, ensure_ascii=False)
    print(f"\n결과가 저장되었습니다: {json_path}")
    
    # CSV 저장
    csv_path = os.path.join(output_dir, f"mia_results_{dataset_name}_{timestamp}.csv")
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Attack Method', 'Accuracy', 'Precision', 'Recall (TPR)', 'FPR', 'F1'])
        for attack_name, metrics in results.items():
            writer.writerow([
                attack_name,
                f"{metrics['Acc']:.4f}",
                f"{metrics['Precision']:.4f}",
                f"{metrics['Recall (TPR)']:.4f}",
                f"{metrics['FPR']:.4f}",
                f"{metrics['F1']:.4f}"
            ])
    print(f"결과가 저장되었습니다: {csv_path}")
    
    return json_path, csv_path


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Membership Inference Attack 실습")
    parser.add_argument("--dataset", type=str, default="wikitext2", 
                       choices=["wikitext2", "imdb", "agnews"],
                       help="사용할 데이터셋")
    parser.add_argument("--save", action="store_true",
                       help="결과를 파일로 저장")
    parser.add_argument("--output-dir", type=str, default="results",
                       help="결과 저장 디렉토리")
    
    args = parser.parse_args()
    
    # 실험 실행
    results = run_experiment(dataset_name=args.dataset)
    
    # 결과 저장
    if args.save:
        save_results(results, args.dataset, args.output_dir)
    
    print("\n실습 완료!")

