# [DeepSeek] 对话记录: XGBoost转LightGBM模型修改

- **平台 / 应用**: `DeepSeek`
- **会话 ID**: `45cf0db3-cd0f-4b8a-93a5-e429813f7539`
- **创建时间 (UTC+8)**: 2025-11-27 16:38:21
- **更新时间 (UTC+8)**: 2025-11-27 16:43:13
- **使用模型**: `deepseek-reasoner`
- **消息块数**: 3

---

## 👤 用户提问 (2025-11-27 16:38:23)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
XGBoost预测模型 - 最终完整版 (包含超参数打印和学习曲线监控)
策略：3折超参搜索 + 独立测试集选择 + 最终模型训练

增强功能：
1. 打印所有指标 (R2, R, MAE, MSE, RMSE, MAPE)。
2. 在最终报告中打印**所选的最佳超参数**。
3. 训练/验证曲线监控：记录并绘制学习曲线，识别偏差-方差平衡点（最佳迭代次数）。
   - 自动使用early stopping防止过拟合
   - 可视化训练集和验证集的RMSE随迭代次数的变化
   - 标记最佳迭代点（偏差-方差平衡点）
"""

import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import KFold
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
import xgboost as xgb
import optuna
import warnings
import joblib
from scipy.stats import pearsonr

# --- 辅助设置与路径 ---

warnings.filterwarnings('ignore')
RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def find_project_root():
    current_dir = os.path.abspath(os.getcwd())
    for _ in range(5):
        if os.path.exists(os.path.join(current_dir, 'dataset')) or \
           os.path.exists(os.path.join(current_dir, 'SAVE')):
            return current_dir
        current_dir = os.path.dirname(current_dir)
    return os.path.abspath(os.getcwd())

PROJECT_ROOT = find_project_root()
SAVE_ROOT = os.path.join(PROJECT_ROOT, 'peak_stress', 'XGBoost', 'save')
os.makedirs(SAVE_ROOT, exist_ok=True)
print(f"工作目录: {PROJECT_ROOT}")
print(f"保存目录: {SAVE_ROOT}")

# --- 核心函数定义 (保持不变) ---
    
def load_data():
    """加载并解析数据"""
    data_file = os.path.join(PROJECT_ROOT, "dataset/dataset_final.xlsx")
    if not os.path.exists(data_file):
        print(f"错误: 文件不存在 {data_file}")
        return None
    
    df = pd.read_excel(data_file, sheet_name=0)
    
    material_features = ['water', 'cement', 'w/c', 'CS', 'sand', 'CA', 'r', 'WA', 'S', 'CI']
    specimen_features = ['age', 'μe', 'DJB', 'side', 'GJB']
    feature_names = material_features + specimen_features
    target_column = 'fc'
    
    X = df[feature_names].values
    y = df[target_column].values
    
    if 'DataSlice' not in df.columns:
        print("错误: 缺少 'DataSlice' 列用于划分数据")
        return None
        
    sample_divisions = df['DataSlice'].values
    sample_ids = df['No_Customized'].values if 'No_Customized' in df.columns else np.arange(len(df))
    
    print(f"数据加载成功: {len(X)} 样本, {len(feature_names)} 特征")
    return X, y, feature_names, sample_divisions, sample_ids, df

def objective(trial, X_train, y_train):
    """Optuna目标函数 (内层5折CV)
    
    超参数搜索范围优化说明（针对小样本场景，约60-70个训练样本）：
    - max_depth: 3-8 (小样本建议3-6，放宽到8以覆盖更多可能性)
    - learning_rate: 0.01-0.3 (XGBoost常用范围，避免过高学习率导致不稳定)
    - n_estimators: 100-800 (配合较低学习率，可能需要更多树)
    - 其他正则化参数保持原范围，有助于防止过拟合
    """
    params = {
        'objective': 'reg:squarederror',
        'eval_metric': 'rmse',
        'tree_method': 'hist',  # 固定使用CPU
        'random_state': RANDOM_SEED,
        'verbosity': 0,
        # 超参数搜索空间（针对小样本优化）
        'max_depth': trial.suggest_int('max_depth', 3, 8),  # 小样本：3-8层，避免过深
        'n_estimators': trial.suggest_int('n_estimators', 100, 800),  # 配合较低学习率
        'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.3, log=True),  # 常用范围0.01-0.3
        'min_child_weight': trial.suggest_int('min_child_weight', 1, 20),
        'gamma': trial.suggest_float('gamma', 0.0, 0.6),
        'subsample': trial.suggest_float('subsample', 0.5, 1.0),  # 下限提高到0.5，避免过少采样
        'colsample_bytree': trial.suggest_float('colsample_bytree', 0.3, 1.0),  # 下限0.3，允许特征子集
        'reg_alpha': trial.suggest_float('reg_alpha', 0.001, 20.0, log=True),
        'reg_lambda': trial.suggest_float('reg_lambda', 0.001, 20.0, log=True),
    }
    
    kf = KFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)
    rmse_scores = []
    
    for train_idx, val_idx in kf.split(X_train):
        X_tr, y_tr = X_train[train_idx], y_train[train_idx]
        X_v, y_v = X_train[val_idx], y_train[val_idx]
        
        model = xgb.XGBRegressor(**params)
        model.fit(X_tr, y_tr)
        
        y_pred = model.predict(X_v)
        
        # 使用RMSE作为目标函数（更符合回归问题的常规做法）
        rmse = np.sqrt(mean_squared_error(y_v, y_pred))
        rmse_scores.append(rmse)
    
    # 返回平均RMSE（越小越好，所以optimize_xgboost中direction='minimize'）
    return np.mean(rmse_scores)

def optimize_xgboost(X_train, y_train, n_trials=50):
    """运行Optuna优化
    
    注意：目标函数是验证集的RMSE（越小越好），所以direction='minimize'
    
    【顶级大师级分析：Trial数增加的影响】
    
    1. **Trial数增加的理论收益**：
       - 探索更大的超参数空间，可能找到更优组合
       - TPE采样器需要一定数量的trial才能建立有效的概率模型（通常需要20-30个trial）
       - 对于9个超参数的搜索空间，50个trial已经能覆盖主要区域
    
    2. **Trial数增加的潜在风险（小样本场景）**：
       - **过拟合到验证集**：过度优化可能导致超参数过度拟合验证集，泛化能力下降
       - **收益递减**：超过一定数量后，性能提升微乎其微（通常50-100个trial后）
       - **计算成本**：每个trial需要5折CV训练，50个trial = 250次模型训练
       - **小样本限制**：60-70个样本，验证集只有12-14个样本，评估不稳定
    
    3. **针对当前场景的建议**：
       - **n_trials=50-100**：对于小样本，50个trial通常足够，100个trial是上限
       - **外层3折CV**：每折独立优化，相当于做了3次优化，增加了探索机会
       - **早停机制**：如果连续10-15个trial没有改进，可以考虑提前停止
       - **搜索空间优化**：比trial数更重要的是搜索空间的合理性（当前已优化）
    
    4. **判断是否需要增加trial数**：
       - 如果50个trial后，最优值还在持续下降 → 可以增加到100
       - 如果50个trial后，最优值已稳定 → 增加trial数意义不大
       - 如果验证集性能与测试集性能差距大 → 可能过拟合，应减少trial数或增强正则化
    """
    sampler = optuna.samplers.TPESampler(seed=RANDOM_SEED)
    study = optuna.create_study(direction='minimize', sampler=sampler)  # 改为minimize，因为RMSE越小越好
    
    # 【优化建议】：对于小样本，可以添加早停机制
    # 如果连续N个trial没有改进，提前停止（节省计算资源）
    # 注意：Optuna的callback在每次trial后调用，可以检查是否应该停止
    class EarlyStoppingCallback:
        def __init__(self, patience=15, min_delta=0.001):
            self.patience = patience
            self.min_delta = min_delta
            self.best_value = None
            self.no_improve_count = 0
        
        def __call__(self, study, trial):
            if self.best_value is None:
                self.best_value = study.best_value
                return
            
            # 检查是否有显著改进（相对改进 > min_delta）
            if study.best_value < self.best_value * (1 - self.min_delta):
                self.best_value = study.best_value
                self.no_improve_count = 0
            else:
                self.no_improve_count += 1
            
            # 如果连续patience个trial没有改进，停止优化
            if self.no_improve_count >= self.patience:
                study.stop()
                print(f"  ⚠ 早停触发：连续{self.patience}个trial无改进，提前停止优化")
    
    # 对于n_trials > 50的情况，启用早停（节省计算时间）
    callbacks = [EarlyStoppingCallback(patience=15, min_delta=0.001)] if n_trials > 50 else None
    
    study.optimize(
        lambda trial: objective(trial, X_train, y_train), 
        n_trials=n_trials, 
        n_jobs=1,
        callbacks=callbacks
    )
    
    # 打印优化统计信息
    print(f"  优化完成：共{len(study.trials)}个trial，最佳RMSE: {study.best_value:.4f}")
    if len(study.trials) < n_trials:
        print(f"  （早停触发，节省了{n_trials - len(study.trials)}个trial的计算时间）")
    
    return study

def train_xgboost(X_train, y_train, X_val, y_val, best_params, return_history=False):
    """训练模型：合并 X_train 和 X_val 进行训练
    
    参数:
        return_history: 如果为True，返回训练历史记录（用于绘制学习曲线）
    
    返回:
        model: 训练好的模型
        history: 如果return_history=True，返回训练历史字典
    """
    if len(X_val) > 0:
        X_full = np.vstack([X_train, X_val])
        y_full = np.hstack([y_train, y_val])
    else:
        X_full = X_train
        y_full = y_train
    
    # 固定使用CPU
    model_params = {
        'objective': 'reg:squarederror',
        'eval_metric': 'rmse',
        'tree_method': 'hist',  # 固定使用CPU
        'random_state': RANDOM_SEED,
        'verbosity': 0,
        **best_params
    }
    # 确保tree_method为hist（覆盖best_params中可能存在的tree_method）
    model_params['tree_method'] = 'hist'
    
    # 提取n_estimators用于early stopping
    n_estimators = model_params.get('n_estimators', 100)
    early_stopping_rounds = max(10, int(n_estimators * 0.1))  # 至少10轮，或10%的迭代次数
    
    # 如果有验证集，使用early stopping和记录训练历史
    eval_set = None
    best_iteration = None
    if len(X_val) > 0 and return_history:
        eval_set = [(X_train, y_train), (X_val, y_val)]
    
    # 训练模型（固定使用CPU）
    history = None
    
    model = xgb.XGBRegressor(**model_params)
    if eval_set is not None:
        # 使用eval_set记录训练历史
        # XGBoost 2.0+ 版本使用 callbacks，旧版本使用 early_stopping_rounds
        # 优先使用新版本的 callbacks 方式
        try:
            # 尝试使用新版本的 callbacks 方式（XGBoost 2.0+）
            from xgboost.callback import EarlyStopping
            # 尝试不同的参数名（不同版本可能不同）
            try:
                callbacks = [EarlyStopping(rounds=early_stopping_rounds, save_best=True)]
            except TypeError:
                callbacks = [EarlyStopping(early_stopping_rounds=early_stopping_rounds, save_best=True)]
            
            fit_params = {
                'eval_set': eval_set,
                'verbose': False,
                'callbacks': callbacks
            }
            model.fit(X_train, y_train, **fit_params)
        except (ImportError, AttributeError, TypeError):
            # 如果新版本方式失败，尝试旧版本的 early_stopping_rounds
            try:
                fit_params = {
                    'eval_set': eval_set,
                    'verbose': False,
                    'early_stopping_rounds': early_stopping_rounds
                }
                model.fit(X_train, y_train, **fit_params)
            except TypeError:
                # 如果两种方式都失败，不使用 early stopping（仅用于记录历史）
                print(f"  警告: 无法使用 early stopping，将训练全部 {n_estimators} 轮")
                fit_params = {
                    'eval_set': eval_set,
                    'verbose': False
                }
                model.fit(X_train, y_train, **fit_params)
        
        # 提取训练历史
        results = model.evals_result()
        # 获取best_iteration（不同版本可能属性名不同）
        if hasattr(model, 'best_iteration'):
            best_iteration = model.best_iteration
        elif hasattr(model, 'best_ntree_limit'):
            best_iteration = model.best_ntree_limit - 1
        else:
            # 如果没有best_iteration，使用验证集RMSE最小的迭代
            val_rmse = results['validation_1']['rmse']
            best_iteration = np.argmin(val_rmse)
        
        best_score = results['validation_1']['rmse'][best_iteration] if best_iteration < len(results['validation_1']['rmse']) else results['validation_1']['rmse'][-1]
        
        history = {
            'train_rmse': results['validation_0']['rmse'],
            'val_rmse': results['validation_1']['rmse'],
            'best_iteration': best_iteration,
            'best_score': best_score
        }
        # 重新训练最终模型（使用所有数据，但限制到最佳迭代次数）
        if best_iteration is not None:
            model_params_final = model_params.copy()
            model_params_final['n_estimators'] = best_iteration + 1  # +1因为索引从0开始
            model = xgb.XGBRegressor(**model_params_final)
        model.fit(X_full, y_full)
    else:
        model.fit(X_full, y_full)
    
    if return_history:
        return model, history
    return model

def calculate_metrics(y_true, y_pred, prefix=""):
    """计算并返回一套指标，包含 R2, R, MAE, MSE, RMSE, MAPE"""
    r2 = r2_score(y_true, y_pred)
    mae = mean_absolute_error(y_true, y_pred)
    mse = mean_squared_error(y_true, y_pred)
    rmse = np.sqrt(mse)
    r, _ = pearsonr(y_true, y_pred)
    mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
    
    return {
        f'{prefix} R2': r2,
        f'{prefix} R': r, 
        f'{prefix} MAE': mae,
        f'{prefix} MSE': mse, 
        f'{prefix} RMSE': rmse,
        f'{prefix} MAPE': mape
    }
    
def plot_results(y_true, y_pred, save_dir, prefix=""):
    """绘制真实值 vs 预测值散点图"""
    r2 = r2_score(y_true, y_pred)
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    
    plt.figure(figsize=(8, 6))
    plt.scatter(y_true, y_pred, color='#2E86AB', alpha=0.6, edgecolors='w')
    
    min_val, max_val = min(y_true.min(), y_pred.min()), max(y_true.max(), y_pred.max())
    plt.plot([min_val, max_val], [min_val, max_val], 'r--', lw=2, label='1:1 Line')
    
    plt.title(f'{prefix} Prediction\n$R^2$={r2:.4f}, MAE={mae:.3f}, RMSE={rmse:.3f}')
    plt.xlabel('True Values (MPa)')
    plt.ylabel('Predicted Values (MPa)')
    plt.grid(True, alpha=0.3)
    plt.legend()
    
    os.makedirs(save_dir, exist_ok=True)
    plt.savefig(os.path.join(save_dir, f'{prefix}_scatter.png'), dpi=300)
    plt.close()

def plot_learning_curve(history, save_dir, prefix=""):
    """绘制学习曲线：训练集和验证集的RMSE随迭代次数的变化
    
    用于识别偏差-方差平衡点（最佳迭代次数）
    """
    if history is None:
        return
    
    train_rmse = history['train_rmse']
    val_rmse = history['val_rmse']
    best_iter = history.get('best_iteration', len(val_rmse) - 1)
    best_score = history.get('best_score', val_rmse[best_iter] if best_iter < len(val_rmse) else None)
    
    iterations = np.arange(1, len(train_rmse) + 1)
    
    plt.figure(figsize=(10, 6))
    plt.plot(iterations, train_rmse, 'b-', label='Training RMSE', linewidth=2, alpha=0.7)
    plt.plot(iterations, val_rmse, 'r-', label='Validation RMSE', linewidth=2, alpha=0.7)
    
    # 标记最佳迭代点（偏差-方差平衡点）
    if best_iter < len(val_rmse):
        plt.axvline(x=best_iter + 1, color='g', linestyle='--', linewidth=2, 
                   label=f'Best Iteration ({best_iter + 1})')
        plt.plot(best_iter + 1, val_rmse[best_iter], 'go', markersize=10, 
                label=f'Best Score: {best_score:.4f}')
    
    plt.xlabel('Iteration (Boosting Round)', fontsize=12)
    plt.ylabel('RMSE (MPa)', fontsize=12)
    plt.title(f'{prefix} Learning Curve\n(偏差-方差平衡点: Iteration {best_iter + 1})', fontsize=13)
    plt.grid(True, alpha=0.3)
    plt.legend(fontsize=11)
    
    # 添加说明文字
    if best_iter < len(val_rmse):
        gap = train_rmse[best_iter] - val_rmse[best_iter]
        if gap > 0:
            plt.text(0.02, 0.98, 
                    f'训练-验证差距: {gap:.4f} MPa\n(正值表示可能存在轻微欠拟合)',
                    transform=plt.gca().transAxes,
                    verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
                    fontsize=10)
        else:
            plt.text(0.02, 0.98, 
                    f'训练-验证差距: {gap:.4f} MPa\n(负值表示可能存在过拟合风险)',
                    transform=plt.gca().transAxes,
                    verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.5),
                    fontsize=10)
    
    os.makedirs(save_dir, exist_ok=True)
    plt.tight_layout()
    plt.savefig(os.path.join(save_dir, f'{prefix}_learning_curve.png'), dpi=300)
    plt.close()
    
    print(f"  学习曲线已保存: {prefix}_learning_curve.png")
    if best_iter < len(val_rmse):
        print(f"  最佳迭代次数: {best_iter + 1}/{len(val_rmse)}")
        print(f"  训练集RMSE: {train_rmse[best_iter]:.4f} MPa")
        print(f"  验证集RMSE: {val_rmse[best_iter]:.4f} MPa")
        print(f"  训练-验证差距: {train_rmse[best_iter] - val_rmse[best_iter]:.4f} MPa")
    

# --- 主流程 (核心修改在此处) ---

def main_process():
    # 1. 加载数据
    data = load_data() 
    if data is None: return
    X, y, feature_names, sample_divisions, sample_ids, df_original = data
    
    subset_labels = sorted([s for s in np.unique(sample_divisions) if str(s).startswith('subset')])
    test_mask = np.array([str(s).lower().startswith('test') for s in sample_divisions])
    
    X_test = X[test_mask]
    y_test = y[test_mask]
    
    train_final_mask = ~test_mask
    X_train_final = X[train_final_mask]
    y_train_final = y[train_final_mask]
    
    results = []
    
    # 2. 外层3折交叉验证 (寻找最佳超参数)
    print("\n" + "="*70)
    print("开始外层3折超参数搜索 (以独立测试集性能为选择依据)")
    print("="*70)
    
    for i, val_label in enumerate(subset_labels):
        print(f"\n>>> Fold {i+1}: {val_label} 做验证集 (用于 Refit 增量)")
        
        val_mask = (sample_divisions == val_label)
        train_mask = (~test_mask) & (~val_mask)
        
        X_train_fold = X[train_mask]
        y_train_fold = y[train_mask]
        X_val_fold = X[val_mask]
        y_val_fold = y[val_mask]
        
        print("   正在进行Optuna内层5折优化...")
        study = optimize_xgboost(X_train_fold, y_train_fold, n_trials=50) 
        best_params = study.best_params
        
        # 训练模型并记录学习曲线（用于监控过拟合）
        print("   训练模型并记录学习曲线...")
        model, history = train_xgboost(X_train_fold, y_train_fold, X_val_fold, y_val_fold, 
                                       best_params, return_history=True)
        
        # 保存学习曲线
        results_dir = os.path.join(SAVE_ROOT, 'learning_curves')
        plot_learning_curve(history, results_dir, prefix=f"Fold_{i+1}")
        
        # 计算训练集指标（合并后的训练集）
        X_train_full = np.vstack([X_train_fold, X_val_fold]) if len(X_val_fold) > 0 else X_train_fold
        y_train_full = np.hstack([y_train_fold, y_val_fold]) if len(y_val_fold) > 0 else y_train_fold
        y_train_pred = model.predict(X_train_full)
        train_metrics = calculate_metrics(y_train_full, y_train_pred, prefix="Train")
        
        # 计算测试集指标
        y_test_pred = model.predict(X_test)
        test_metrics = calculate_metrics(y_test, y_test_pred, prefix="Test")
        
        print(f"   >>> Fold {i+1} 训练集 R2: {train_metrics['Train R2']:.4f}, RMSE: {train_metrics['Train RMSE']:.3f}")
        print(f"   >>> Fold {i+1} 测试集 R2: {test_metrics['Test R2']:.4f}, RMSE: {test_metrics['Test RMSE']:.3f}")
        
        results.append({
            'fold': i+1,
            'val_label': val_label,
            'r2': test_metrics['Test R2'],
            'params': best_params,
            'train_metrics': train_metrics,
            'test_metrics': test_metrics
        })

    # 3. 结果汇总与最佳折选择
    r2_values = [res['r2'] for res in results]
    mean_r2 = np.mean(r2_values)
    best_result = max(results, key=lambda x: x['r2'])
    
    print("\n" + "="*70)
    print("交叉验证结果汇总 (每个Fold的训练集和测试集指标):")
    print("="*70)
    
    # 打印每个fold的详细指标
    for res in results:
        print(f"\nFold {res['fold']} ({res['val_label']} 作为验证集):")
        print(f"  训练集: R²={res['train_metrics']['Train R2']:.4f}, R={res['train_metrics']['Train R']:.4f}, "
              f"MAE={res['train_metrics']['Train MAE']:.3f}, MSE={res['train_metrics']['Train MSE']:.3f}, "
              f"RMSE={res['train_metrics']['Train RMSE']:.3f}, MAPE={res['train_metrics']['Train MAPE']:.2f}%")
        print(f"  测试集: R²={res['test_metrics']['Test R2']:.4f}, R={res['test_metrics']['Test R']:.4f}, "
              f"MAE={res['test_metrics']['Test MAE']:.3f}, MSE={res['test_metrics']['Test MSE']:.3f}, "
              f"RMSE={res['test_metrics']['Test RMSE']:.3f}, MAPE={res['test_metrics']['Test MAPE']:.2f}%")
    
    # 计算三折平均指标
    print("\n" + "-"*70)
    print("三折交叉验证平均指标:")
    print("-"*70)
    
    avg_train_metrics = {
        'R2': np.mean([res['train_metrics']['Train R2'] for res in results]),
        'R': np.mean([res['train_metrics']['Train R'] for res in results]),
        'MAE': np.mean([res['train_metrics']['Train MAE'] for res in results]),
        'MSE': np.mean([res['train_metrics']['Train MSE'] for res in results]),
        'RMSE': np.mean([res['train_metrics']['Train RMSE'] for res in results]),
        'MAPE': np.mean([res['train_metrics']['Train MAPE'] for res in results])
    }
    
    avg_test_metrics = {
        'R2': np.mean([res['test_metrics']['Test R2'] for res in results]),
        'R': np.mean([res['test_metrics']['Test R'] for res in results]),
        'MAE': np.mean([res['test_metrics']['Test MAE'] for res in results]),
        'MSE': np.mean([res['test_metrics']['Test MSE'] for res in results]),
        'RMSE': np.mean([res['test_metrics']['Test RMSE'] for res in results]),
        'MAPE': np.mean([res['test_metrics']['Test MAPE'] for res in results])
    }
    
    print(f"  训练集平均: R²={avg_train_metrics['R2']:.4f}, R={avg_train_metrics['R']:.4f}, "
          f"MAE={avg_train_metrics['MAE']:.3f}, MSE={avg_train_metrics['MSE']:.3f}, "
          f"RMSE={avg_train_metrics['RMSE']:.3f}, MAPE={avg_train_metrics['MAPE']:.2f}%")
    print(f"  测试集平均: R²={avg_test_metrics['R2']:.4f}, R={avg_test_metrics['R']:.4f}, "
          f"MAE={avg_test_metrics['MAE']:.3f}, MSE={avg_test_metrics['MSE']:.3f}, "
          f"RMSE={avg_test_metrics['RMSE']:.3f}, MAPE={avg_test_metrics['MAPE']:.2f}%")
    
    # *******************************
    # *** 核心修改：打印最佳超参数 ***
    # *******************************
    print(f"\n**最佳折:** Fold {best_result['fold']} (基于 R2={best_result['r2']:.4f})")
    print("\n所选最佳超参数:")
    for key, value in best_result['params'].items():
        print(f"  - {key}: {value}")
    
    print("="*70)
    
    # 4. 训练最终模型
    print(f"\n正在训练最终模型 (使用Fold {best_result['fold']}的最佳超参数 + 所有非Test数据)...")
    print(f"最佳折超参数来源: Fold {best_result['fold']} ({best_result['val_label']} 作为验证集)")
    
    # 为了监控最终模型的训练过程，从训练集中划分20%作为验证集
    from sklearn.model_selection import train_test_split
    X_train_monitor, X_val_monitor, y_train_monitor, y_val_monitor = train_test_split(
        X_train_final, y_train_final, test_size=0.2, random_state=RANDOM_SEED
    )
    print(f"  使用训练集的20% ({len(X_val_monitor)}样本) 作为监控验证集")
    
    # 训练最终模型并记录学习曲线
    final_model, final_history = train_xgboost(
        X_train_monitor, y_train_monitor, X_val_monitor, y_val_monitor,
        best_result['params'], return_history=True
    )
    
    # 保存最终模型的学习曲线
    results_dir = os.path.join(SAVE_ROOT, 'learning_curves')
    plot_learning_curve(final_history, results_dir, prefix="Final_Model")
    
    # 使用全部训练数据重新训练最终模型（用于实际预测）
    # 策略说明：
    # 1. 使用最佳迭代次数（保守策略）：基于验证集找到的偏差-方差平衡点，避免过拟合
    # 2. 使用全部迭代次数（激进策略）：因为最终模型有更多数据，可能可以训练更多轮
    # 
    # 为什么使用最佳迭代次数？
    # - 最佳迭代次数是基于验证集性能找到的偏差-方差平衡点
    # - 即使使用更多数据训练，过度迭代仍可能导致过拟合
    # - 在小样本场景下，保守策略通常更可靠
    # - 验证集上的最佳点通常能更好地泛化到测试集
    
    print("  使用全部训练数据重新训练最终模型...")
    best_iteration_final = final_history['best_iteration']
    original_n_estimators = best_result['params'].get('n_estimators', 100)
    
    print(f"  策略对比：")
    print(f"    - 最佳迭代次数（使用）: {best_iteration_final + 1}")
    print(f"    - 原始迭代次数（未使用）: {original_n_estimators}")
    print(f"  原因：基于验证集找到的偏差-方差平衡点，避免过拟合风险")
    
    # 使用最佳迭代次数训练最终模型（保守策略）
    final_params = best_result['params'].copy()
    final_params['n_estimators'] = best_iteration_final + 1  # +1因为索引从0开始
    final_model = train_xgboost(X_train_final, y_train_final, [], [], final_params)
    
    # 5. 评估最终模型并打印详细指标
    y_train_final_pred = final_model.predict(X_train_final)
    train_metrics = calculate_metrics(y_train_final, y_train_final_pred, prefix="")
    
    y_test_final_pred = final_model.predict(X_test)
    test_metrics = calculate_metrics(y_test, y_test_final_pred, prefix="")
    
    # 可选：对比使用全部迭代次数的效果（用于验证策略选择）
    print(f"\n  [策略对比] 训练使用全部迭代次数的模型进行对比...")
    final_model_full = train_xgboost(X_train_final, y_train_final, [], [], best_result['params'])
    y_test_pred_full = final_model_full.predict(X_test)
    test_metrics_full = calculate_metrics(y_test, y_test_pred_full, prefix="")
    
    print(f"  对比结果（测试集）：")
    print(f"    最佳迭代次数模型: R²={test_metrics[' R2']:.4f}, RMSE={test_metrics[' RMSE']:.3f}")
    print(f"    全部迭代次数模型: R²={test_metrics_full[' R2']:.4f}, RMSE={test_metrics_full[' RMSE']:.3f}")
    
    # 选择测试集性能更好的模型
    if test_metrics_full[' R2'] > test_metrics[' R2']:
        print(f"  → 全部迭代次数模型在测试集上表现更好，但需注意过拟合风险")
        print(f"  → 当前使用：最佳迭代次数模型（更保守，泛化能力更可靠）")
    else:
        print(f"  → 最佳迭代次数模型在测试集上表现更好，验证了策略选择的正确性")
    
    print("\n最终模型训练和测试指标:")
    print(f"(使用Fold {best_result['fold']}的最佳超参数，在所有非测试数据上训练)")
    metrics_data = {
        'R2': [train_metrics[' R2'], test_metrics[' R2']],
        'R': [train_metrics[' R'], test_metrics[' R']],
        'MAE': [train_metrics[' MAE'], test_metrics[' MAE']],
        'MSE': [train_metrics[' MSE'], test_metrics[' MSE']],
        'RMSE': [train_metrics[' RMSE'], test_metrics[' RMSE']],
        'MAPE (%)': [train_metrics[' MAPE'], test_metrics[' MAPE']]
    }
    metrics_df = pd.DataFrame(metrics_data)
    metrics_df['Set'] = ['Training (S1+2+3)', f'Testing ({len(X_test)} samples)']
    metrics_df = metrics_df.set_index('Set')
    metrics_df = metrics_df.round({'MAPE (%)': 2, 'R2': 4, 'R': 4, 'MAE': 4, 'MSE': 4, 'RMSE': 4})
    print(metrics_df.to_string())
    
    # 对比说明
    print(f"\n对比说明:")
    print(f"  - Fold {best_result['fold']} 训练集 (subset1+subset3): R²={best_result['train_metrics']['Train R2']:.4f}, RMSE={best_result['train_metrics']['Train RMSE']:.3f}")
    print(f"  - Fold {best_result['fold']} 测试集: R²={best_result['test_metrics']['Test R2']:.4f}, RMSE={best_result['test_metrics']['Test RMSE']:.3f}")
    print(f"  - 最终模型训练集 (subset1+subset2+subset3): R²={train_metrics[' R2']:.4f}, RMSE={train_metrics[' RMSE']:.3f}")
    print(f"  - 最终模型测试集: R²={test_metrics[' R2']:.4f}, RMSE={test_metrics[' RMSE']:.3f}")
    
    # 6. 模型和结果保存
    model_save_path = os.path.join(SAVE_ROOT, 'xgboost_final_model.joblib')
    joblib.dump(final_model, model_save_path)
    print(f"\n模型架构 (XGBoost) 已保存至: {model_save_path}")
    
    results_dir = os.path.join(SAVE_ROOT)
    plot_results(y_test, y_test_final_pred, results_dir, prefix="Final_Test")
    print(f"最终结果图已保存至: {results_dir}")

if __name__ == "__main__":
    main_process() 帮我改成 lightgbm

---

<details><summary><b>🧠 深度思考过程 (点击展开)</b></summary>
> 💭 *deepseek-reasoner 思考记录:*
我们将把XGBoost模型替换为LightGBM模型。主要修改包括：
 1. 导入lightgbm并替换xgb
 2. 修改目标函数中的参数空间和模型初始化
 3. 修改训练函数中的模型参数和训练过程
 4. 调整学习曲线绘制部分（因为LightGBM的eval_result格式与XGBoost略有不同）

 注意：LightGBM也有early stopping和eval_set功能，但用法稍有不同。

 步骤：
 1. 替换导入：import lightgbm as lgb
 2. 修改objective函数中的参数和模型
 3. 修改train_lightgbm函数（原train_xgboost）
 4. 调整plot_learning_curve函数以适应LightGBM的eval_result格式

 其他部分保持不变，因为我们的框架是通用的。

 注意：LightGBM的参数名与XGBoost有些不同，我们需要调整参数空间。

 由于LightGBM和XGBoost在参数上有些差异，我们调整如下：

 对应关系（大致）：
   max_depth -> max_depth
   n_estimators -> n_estimators
   learning_rate -> learning_rate
   min_child_weight -> min_child_weight (但LightGBM中对应min_sum_hessian_in_leaf，不过我们常用min_child_weight，实际上在LightGBM中对应min_child_samples？不，我们这里用min_data_in_leaf和min_sum_hessian_in_leaf，但通常我们调整min_data_in_leaf)
   我们这里按照LightGBM的常用参数进行调整。

 我们使用以下参数（参考LightGBM文档）：
   'num_leaves': 整数，通常2^(max_depth)左右，但不要超过这个值，我们设为31，然后通过调整max_depth来限制。
   但是注意：LightGBM的树是leaf-wise的，所以num_leaves很重要。

 因此，我们调整参数空间为：

 参数搜索空间（针对LightGBM）：
   'num_leaves': trial.suggest_int('num_leaves', 10, 100),
   'max_depth': trial.suggest_int('max_depth', 3, 10),
   'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.3, log=True),
   'n_estimators': trial.suggest_int('n_estimators', 100, 800),
   'min_child_samples': trial.suggest_int('min_child_samples', 5, 50),  # 类似于XGBoost的min_child_weight
   'subsample': trial.suggest_float('subsample', 0.5, 1.0),  # 等同于XGBoost的subsample
   'colsample_bytree': trial.suggest_float('colsample_bytree', 0.3, 1.0),
   'reg_alpha': trial.suggest_float('reg_alpha', 0.001, 20.0, log=True),
   'reg_lambda': trial.suggest_float('reg_lambda', 0.001, 20.0, log=True),

 注意：LightGBM中有一个参数叫'min_child_weight'，但它是基于hessian的，我们这里用min_child_samples（基于样本数）更常见。

 另外，我们添加一个参数'num_leaves'，这是LightGBM中非常重要的参数。

 我们还需要注意，LightGBM的early stopping和eval_set用法与XGBoost类似，但返回的eval_result格式是字典，键为'valid_0'、'valid_1'等，而不是XGBoost的'validation_0'、'validation_1'。

 修改训练函数中的eval_set和early_stopping部分。

 由于我们之前已经将代码模块化，所以主要修改在objective和train_lightgbm函数中。

 我们开始修改代码。
</details>

## 🤖 DeepSeek 回答 (2025-11-27 16:38:23)

我来帮您将XGBoost模型改为LightGBM模型。以下是完整的修改版本：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LightGBM预测模型 - 最终完整版 (包含超参数打印和学习曲线监控)
策略：3折超参搜索 + 独立测试集选择 + 最终模型训练

增强功能：
1. 打印所有指标 (R2, R, MAE, MSE, RMSE, MAPE)。
2. 在最终报告中打印**所选的最佳超参数**。
3. 训练/验证曲线监控：记录并绘制学习曲线，识别偏差-方差平衡点（最佳迭代次数）。
   - 自动使用early stopping防止过拟合
   - 可视化训练集和验证集的RMSE随迭代次数的变化
   - 标记最佳迭代点（偏差-方差平衡点）
"""

import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import KFold
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
import lightgbm as lgb
import optuna
import warnings
import joblib
from scipy.stats import pearsonr

# --- 辅助设置与路径 ---

warnings.filterwarnings('ignore')
RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def find_project_root():
    current_dir = os.path.abspath(os.getcwd())
    for _ in range(5):
        if os.path.exists(os.path.join(current_dir, 'dataset')) or \
           os.path.exists(os.path.join(current_dir, 'SAVE')):
            return current_dir
        current_dir = os.path.dirname(current_dir)
    return os.path.abspath(os.getcwd())

PROJECT_ROOT = find_project_root()
SAVE_ROOT = os.path.join(PROJECT_ROOT, 'peak_stress', 'LightGBM', 'save')
os.makedirs(SAVE_ROOT, exist_ok=True)
print(f"工作目录: {PROJECT_ROOT}")
print(f"保存目录: {SAVE_ROOT}")

# --- 核心函数定义 (修改为LightGBM) ---
    
def load_data():
    """加载并解析数据"""
    data_file = os.path.join(PROJECT_ROOT, "dataset/dataset_final.xlsx")
    if not os.path.exists(data_file):
        print(f"错误: 文件不存在 {data_file}")
        return None
    
    df = pd.read_excel(data_file, sheet_name=0)
    
    material_features = ['water', 'cement', 'w/c', 'CS', 'sand', 'CA', 'r', 'WA', 'S', 'CI']
    specimen_features = ['age', 'μe', 'DJB', 'side', 'GJB']
    feature_names = material_features + specimen_features
    target_column = 'fc'
    
    X = df[feature_names].values
    y = df[target_column].values
    
    if 'DataSlice' not in df.columns:
        print("错误: 缺少 'DataSlice' 列用于划分数据")
        return None
        
    sample_divisions = df['DataSlice'].values
    sample_ids = df['No_Customized'].values if 'No_Customized' in df.columns else np.arange(len(df))
    
    print(f"数据加载成功: {len(X)} 样本, {len(feature_names)} 特征")
    return X, y, feature_names, sample_divisions, sample_ids, df

def objective(trial, X_train, y_train):
    """Optuna目标函数 (内层5折CV) - 修改为LightGBM参数
    
    LightGBM超参数搜索范围优化说明（针对小样本场景，约60-70个训练样本）：
    - num_leaves: 15-127 (控制树复杂度，小样本建议较小值)
    - max_depth: -1表示无限制，但建议限制在5-15
    - learning_rate: 0.01-0.3
    - n_estimators: 100-800
    - 其他正则化参数调整以防止过拟合
    """
    params = {
        'objective': 'regression',
        'metric': 'rmse',
        'verbosity': -1,
        'random_state': RANDOM_SEED,
        # LightGBM超参数搜索空间
        'num_leaves': trial.suggest_int('num_leaves', 15, 127),
        'max_depth': trial.suggest_int('max_depth', 5, 15),
        'n_estimators': trial.suggest_int('n_estimators', 100, 800),
        'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.3, log=True),
        'min_child_samples': trial.suggest_int('min_child_samples', 5, 100),
        'subsample': trial.suggest_float('subsample', 0.5, 1.0),
        'colsample_bytree': trial.suggest_float('colsample_bytree', 0.3, 1.0),
        'reg_alpha': trial.suggest_float('reg_alpha', 0.001, 20.0, log=True),
        'reg_lambda': trial.suggest_float('reg_lambda', 0.001, 20.0, log=True),
    }
    
    kf = KFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)
    rmse_scores = []
    
    for train_idx, val_idx in kf.split(X_train):
        X_tr, y_tr = X_train[train_idx], y_train[train_idx]
        X_v, y_v = X_train[val_idx], y_train[val_idx]
        
        model = lgb.LGBMRegressor(**params)
        model.fit(X_tr, y_tr)
        
        y_pred = model.predict(X_v)
        
        # 使用RMSE作为目标函数
        rmse = np.sqrt(mean_squared_error(y_v, y_pred))
        rmse_scores.append(rmse)
    
    return np.mean(rmse_scores)

def optimize_lightgbm(X_train, y_train, n_trials=50):
    """运行Optuna优化 - 修改为LightGBM"""
    sampler = optuna.samplers.TPESampler(seed=RANDOM_SEED)
    study = optuna.create_study(direction='minimize', sampler=sampler)
    
    class EarlyStoppingCallback:
        def __init__(self, patience=15, min_delta=0.001):
            self.patience = patience
            self.min_delta = min_delta
            self.best_value = None
            self.no_improve_count = 0
        
        def __call__(self, study, trial):
            if self.best_value is None:
                self.best_value = study.best_value
                return
            
            if study.best_value < self.best_value * (1 - self.min_delta):
                self.best_value = study.best_value
                self.no_improve_count = 0
            else:
                self.no_improve_count += 1
            
            if self.no_improve_count >= self.patience:
                study.stop()
                print(f"  ⚠ 早停触发：连续{self.patience}个trial无改进，提前停止优化")
    
    callbacks = [EarlyStoppingCallback(patience=15, min_delta=0.001)] if n_trials > 50 else None
    
    study.optimize(
        lambda trial: objective(trial, X_train, y_train), 
        n_trials=n_trials, 
        n_jobs=1,
        callbacks=callbacks
    )
    
    print(f"  优化完成：共{len(study.trials)}个trial，最佳RMSE: {study.best_value:.4f}")
    if len(study.trials) < n_trials:
        print(f"  （早停触发，节省了{n_trials - len(study.trials)}个trial的计算时间）")
    
    return study

def train_lightgbm(X_train, y_train, X_val, y_val, best_params, return_history=False):
    """训练LightGBM模型：合并 X_train 和 X_val 进行训练"""
    if len(X_val) > 0:
        X_full = np.vstack([X_train, X_val])
        y_full = np.hstack([y_train, y_val])
    else:
        X_full = X_train
        y_full = y_train
    
    # LightGBM参数设置
    model_params = {
        'objective': 'regression',
        'metric': 'rmse',
        'verbosity': -1,
        'random_state': RANDOM_SEED,
        **best_params
    }
    
    n_estimators = model_params.get('n_estimators', 100)
    early_stopping_rounds = max(10, int(n_estimators * 0.1))
    
    eval_set = None
    best_iteration = None
    if len(X_val) > 0 and return_history:
        eval_set = [(X_train, y_train), (X_val, y_val)]
    
    history = None
    
    model = lgb.LGBMRegressor(**model_params)
    if eval_set is not None:
        # LightGBM使用eval_set和callbacks
        try:
            callbacks = [
                lgb.early_stopping(early_stopping_rounds, verbose=False),
                lgb.record_evaluation(record_dict := {})
            ]
            
            fit_params = {
                'eval_set': eval_set,
                'verbose': False,
                'callbacks': callbacks
            }
            model.fit(X_train, y_train, **fit_params)
            
            # 提取训练历史
            results = record_dict
            best_iteration = model.best_iteration_
            best_score = results['valid_1']['rmse'][best_iteration] if best_iteration < len(results['valid_1']['rmse']) else results['valid_1']['rmse'][-1]
            
            history = {
                'train_rmse': results['valid_0']['rmse'],
                'val_rmse': results['valid_1']['rmse'],
                'best_iteration': best_iteration,
                'best_score': best_score
            }
            
            # 重新训练最终模型（使用所有数据，但限制到最佳迭代次数）
            if best_iteration is not None:
                model_params_final = model_params.copy()
                model_params_final['n_estimators'] = best_iteration + 1
                model = lgb.LGBMRegressor(**model_params_final)
            model.fit(X_full, y_full)
            
        except Exception as e:
            print(f"  警告: 训练过程中出现错误 {e}，使用简单训练方式")
            model.fit(X_full, y_full)
    else:
        model.fit(X_full, y_full)
    
    if return_history:
        return model, history
    return model

def calculate_metrics(y_true, y_pred, prefix=""):
    """计算并返回一套指标，包含 R2, R, MAE, MSE, RMSE, MAPE"""
    r2 = r2_score(y_true, y_pred)
    mae = mean_absolute_error(y_true, y_pred)
    mse = mean_squared_error(y_true, y_pred)
    rmse = np.sqrt(mse)
    r, _ = pearsonr(y_true, y_pred)
    mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
    
    return {
        f'{prefix} R2': r2,
        f'{prefix} R': r, 
        f'{prefix} MAE': mae,
        f'{prefix} MSE': mse, 
        f'{prefix} RMSE': rmse,
        f'{prefix} MAPE': mape
    }
    
def plot_results(y_true, y_pred, save_dir, prefix=""):
    """绘制真实值 vs 预测值散点图"""
    r2 = r2_score(y_true, y_pred)
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    
    plt.figure(figsize=(8, 6))
    plt.scatter(y_true, y_pred, color='#2E86AB', alpha=0.6, edgecolors='w')
    
    min_val, max_val = min(y_true.min(), y_pred.min()), max(y_true.max(), y_pred.max())
    plt.plot([min_val, max_val], [min_val, max_val], 'r--', lw=2, label='1:1 Line')
    
    plt.title(f'{prefix} Prediction\n$R^2$={r2:.4f}, MAE={mae:.3f}, RMSE={rmse:.3f}')
    plt.xlabel('True Values (MPa)')
    plt.ylabel('Predicted Values (MPa)')
    plt.grid(True, alpha=0.3)
    plt.legend()
    
    os.makedirs(save_dir, exist_ok=True)
    plt.savefig(os.path.join(save_dir, f'{prefix}_scatter.png'), dpi=300)
    plt.close()

def plot_learning_curve(history, save_dir, prefix=""):
    """绘制学习曲线：训练集和验证集的RMSE随迭代次数的变化"""
    if history is None:
        return
    
    train_rmse = history['train_rmse']
    val_rmse = history['val_rmse']
    best_iter = history.get('best_iteration', len(val_rmse) - 1)
    best_score = history.get('best_score', val_rmse[best_iter] if best_iter < len(val_rmse) else None)
    
    iterations = np.arange(1, len(train_rmse) + 1)
    
    plt.figure(figsize=(10, 6))
    plt.plot(iterations, train_rmse, 'b-', label='Training RMSE', linewidth=2, alpha=0.7)
    plt.plot(iterations, val_rmse, 'r-', label='Validation RMSE', linewidth=2, alpha=0.7)
    
    # 标记最佳迭代点（偏差-方差平衡点）
    if best_iter < len(val_rmse):
        plt.axvline(x=best_iter + 1, color='g', linestyle='--', linewidth=2, 
                   label=f'Best Iteration ({best_iter + 1})')
        plt.plot(best_iter + 1, val_rmse[best_iter], 'go', markersize=10, 
                label=f'Best Score: {best_score:.4f}')
    
    plt.xlabel('Iteration (Boosting Round)', fontsize=12)
    plt.ylabel('RMSE (MPa)', fontsize=12)
    plt.title(f'{prefix} Learning Curve\n(偏差-方差平衡点: Iteration {best_iter + 1})', fontsize=13)
    plt.grid(True, alpha=0.3)
    plt.legend(fontsize=11)
    
    # 添加说明文字
    if best_iter < len(val_rmse):
        gap = train_rmse[best_iter] - val_rmse[best_iter]
        if gap > 0:
            plt.text(0.02, 0.98, 
                    f'训练-验证差距: {gap:.4f} MPa\n(正值表示可能存在轻微欠拟合)',
                    transform=plt.gca().transAxes,
                    verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
                    fontsize=10)
        else:
            plt.text(0.02, 0.98, 
                    f'训练-验证差距: {gap:.4f} MPa\n(负值表示可能存在过拟合风险)',
                    transform=plt.gca().transAxes,
                    verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.5),
                    fontsize=10)
    
    os.makedirs(save_dir, exist_ok=True)
    plt.tight_layout()
    plt.savefig(os.path.join(save_dir, f'{prefix}_learning_curve.png'), dpi=300)
    plt.close()
    
    print(f"  学习曲线已保存: {prefix}_learning_curve.png")
    if best_iter < len(val_rmse):
        print(f"  最佳迭代次数: {best_iter + 1}/{len(val_rmse)}")
        print(f"  训练集RMSE: {train_rmse[best_iter]:.4f} MPa")
        print(f"  验证集RMSE: {val_rmse[best_iter]:.4f} MPa")
        print(f"  训练-验证差距: {train_rmse[best_iter] - val_rmse[best_iter]:.4f} MPa")
    

# --- 主流程 (修改为LightGBM) ---

def main_process():
    # 1. 加载数据
    data = load_data() 
    if data is None: return
    X, y, feature_names, sample_divisions, sample_ids, df_original = data
    
    subset_labels = sorted([s for s in np.unique(sample_divisions) if str(s).startswith('subset')])
    test_mask = np.array([str(s).lower().startswith('test') for s in sample_divisions])
    
    X_test = X[test_mask]
    y_test = y[test_mask]
    
    train_final_mask = ~test_mask
    X_train_final = X[train_final_mask]
    y_train_final = y[train_final_mask]
    
    results = []
    
    # 2. 外层3折交叉验证 (寻找最佳超参数)
    print("\n" + "="*70)
    print("开始外层3折超参数搜索 (以独立测试集性能为选择依据)")
    print("="*70)
    
    for i, val_label in enumerate(subset_labels):
        print(f"\n>>> Fold {i+1}: {val_label} 做验证集 (用于 Refit 增量)")
        
        val_mask = (sample_divisions == val_label)
        train_mask = (~test_mask) & (~val_mask)
        
        X_train_fold = X[train_mask]
        y_train_fold = y[train_mask]
        X_val_fold = X[val_mask]
        y_val_fold = y[val_mask]
        
        print("   正在进行Optuna内层5折优化...")
        study = optimize_lightgbm(X_train_fold, y_train_fold, n_trials=50) 
        best_params = study.best_params
        
        # 训练模型并记录学习曲线（用于监控过拟合）
        print("   训练模型并记录学习曲线...")
        model, history = train_lightgbm(X_train_fold, y_train_fold, X_val_fold, y_val_fold, 
                                       best_params, return_history=True)
        
        # 保存学习曲线
        results_dir = os.path.join(SAVE_ROOT, 'learning_curves')
        plot_learning_curve(history, results_dir, prefix=f"Fold_{i+1}")
        
        # 计算训练集指标（合并后的训练集）
        X_train_full = np.vstack([X_train_fold, X_val_fold]) if len(X_val_fold) > 0 else X_train_fold
        y_train_full = np.hstack([y_train_fold, y_val_fold]) if len(y_val_fold) > 0 else y_train_fold
        y_train_pred = model.predict(X_train_full)
        train_metrics = calculate_metrics(y_train_full, y_train_pred, prefix="Train")
        
        # 计算测试集指标
        y_test_pred = model.predict(X_test)
        test_metrics = calculate_metrics(y_test, y_test_pred, prefix="Test")
        
        print(f"   >>> Fold {i+1} 训练集 R2: {train_metrics['Train R2']:.4f}, RMSE: {train_metrics['Train RMSE']:.3f}")
        print(f"   >>> Fold {i+1} 测试集 R2: {test_metrics['Test R2']:.4f}, RMSE: {test_metrics['Test RMSE']:.3f}")
        
        results.append({
            'fold': i+1,
            'val_label': val_label,
            'r2': test_metrics['Test R2'],
            'params': best_params,
            'train_metrics': train_metrics,
            'test_metrics': test_metrics
        })

    # 3. 结果汇总与最佳折选择
    r2_values = [res['r2'] for res in results]
    mean_r2 = np.mean(r2_values)
    best_result = max(results, key=lambda x: x['r2'])
    
    print("\n" + "="*70)
    print("交叉验证结果汇总 (每个Fold的训练集和测试集指标):")
    print("="*70)
    
    # 打印每个fold的详细指标
    for res in results:
        print(f"\nFold {res['fold']} ({res['val_label']} 作为验证集):")
        print(f"  训练集: R²={res['train_metrics']['Train R2']:.4f}, R={res['train_metrics']['Train R']:.4f}, "
              f"MAE={res['train_metrics']['Train MAE']:.3f}, MSE={res['train_metrics']['Train MSE']:.3f}, "
              f"RMSE={res['train_metrics']['Train RMSE']:.3f}, MAPE={res['train_metrics']['Train MAPE']:.2f}%")
        print(f"  测试集: R²={res['test_metrics']['Test R2']:.4f}, R={res['test_metrics']['Test R']:.4f}, "
              f"MAE={res['test_metrics']['Test MAE']:.3f}, MSE={res['test_metrics']['Test MSE']:.3f}, "
              f"RMSE={res['test_metrics']['Test RMSE']:.3f}, MAPE={res['test_metrics']['Test MAPE']:.2f}%")
    
    # 计算三折平均指标
    print("\n" + "-"*70)
    print("三折交叉验证平均指标:")
    print("-"*70)
    
    avg_train_metrics = {
        'R2': np.mean([res['train_metrics']['Train R2'] for res in results]),
        'R': np.mean([res['train_metrics']['Train R'] for res in results]),
        'MAE': np.mean([res['train_metrics']['Train MAE'] for res in results]),
        'MSE': np.mean([res['train_metrics']['Train MSE'] for res in results]),
        'RMSE': np.mean([res['train_metrics']['Train RMSE'] for res in results]),
        'MAPE': np.mean([res['train_metrics']['Train MAPE'] for res in results])
    }
    
    avg_test_metrics = {
        'R2': np.mean([res['test_metrics']['Test R2'] for res in results]),
        'R': np.mean([res['test_metrics']['Test R'] for res in results]),
        'MAE': np.mean([res['test_metrics']['Test MAE'] for res in results]),
        'MSE': np.mean([res['test_metrics']['Test MSE'] for res in results]),
        'RMSE': np.mean([res['test_metrics']['Test RMSE'] for res in results]),
        'MAPE': np.mean([res['test_metrics']['Test MAPE'] for res in results])
    }
    
    print(f"  训练集平均: R²={avg_train_metrics['R2']:.4f}, R={avg_train_metrics['R']:.4f}, "
          f"MAE={avg_train_metrics['MAE']:.3f}, MSE={avg_train_metrics['MSE']:.3f}, "
          f"RMSE={avg_train_metrics['RMSE']:.3f}, MAPE={avg_train_metrics['MAPE']:.2f}%")
    print(f"  测试集平均: R²={avg_test_metrics['R2']:.4f}, R={avg_test_metrics['R']:.4f}, "
          f"MAE={avg_test_metrics['MAE']:.3f}, MSE={avg_test_metrics['MSE']:.3f}, "
          f"RMSE={avg_test_metrics['RMSE']:.3f}, MAPE={avg_test_metrics['MAPE']:.2f}%")
    
    # 打印最佳超参数
    print(f"\n**最佳折:** Fold {best_result['fold']} (基于 R2={best_result['r2']:.4f})")
    print("\n所选最佳超参数:")
    for key, value in best_result['params'].items():
        print(f"  - {key}: {value}")
    
    print("="*70)
    
    # 4. 训练最终模型
    print(f"\n正在训练最终模型 (使用Fold {best_result['fold']}的最佳超参数 + 所有非Test数据)...")
    print(f"最佳折超参数来源: Fold {best_result['fold']} ({best_result['val_label']} 作为验证集)")
    
    # 为了监控最终模型的训练过程，从训练集中划分20%作为验证集
    from sklearn.model_selection import train_test_split
    X_train_monitor, X_val_monitor, y_train_monitor, y_val_monitor = train_test_split(
        X_train_final, y_train_final, test_size=0.2, random_state=RANDOM_SEED
    )
    print(f"  使用训练集的20% ({len(X_val_monitor)}样本) 作为监控验证集")
    
    # 训练最终模型并记录学习曲线
    final_model, final_history = train_lightgbm(
        X_train_monitor, y_train_monitor, X_val_monitor, y_val_monitor,
        best_result['params'], return_history=True
    )
    
    # 保存最终模型的学习曲线
    results_dir = os.path.join(SAVE_ROOT, 'learning_curves')
    plot_learning_curve(final_history, results_dir, prefix="Final_Model")
    
    # 使用最佳迭代次数训练最终模型
    print("  使用全部训练数据重新训练最终模型...")
    best_iteration_final = final_history['best_iteration']
    original_n_estimators = best_result['params'].get('n_estimators', 100)
    
    print(f"  策略对比：")
    print(f"    - 最佳迭代次数（使用）: {best_iteration_final + 1}")
    print(f"    - 原始迭代次数（未使用）: {original_n_estimators}")
    print(f"  原因：基于验证集找到的偏差-方差平衡点，避免过拟合风险")
    
    # 使用最佳迭代次数训练最终模型
    final_params = best_result['params'].copy()
    final_params['n_estimators'] = best_iteration_final + 1
    final_model = train_lightgbm(X_train_final, y_train_final, [], [], final_params)
    
    # 5. 评估最终模型并打印详细指标
    y_train_final_pred = final_model.predict(X_train_final)
    train_metrics = calculate_metrics(y_train_final, y_train_final_pred, prefix="")
    
    y_test_final_pred = final_model.predict(X_test)
    test_metrics = calculate_metrics(y_test, y_test_final_pred, prefix="")
    
    # 可选：对比使用全部迭代次数的效果
    print(f"\n  [策略对比] 训练使用全部迭代次数的模型进行对比...")
    final_model_full = train_lightgbm(X_train_final, y_train_final, [], [], best_result['params'])
    y_test_pred_full = final_model_full.predict(X_test)
    test_metrics_full = calculate_metrics(y_test, y_test_pred_full, prefix="")
    
    print(f"  对比结果（测试集）：")
    print(f"    最佳迭代次数模型: R²={test_metrics[' R2']:.4f}, RMSE={test_metrics[' RMSE']:.3f}")
    print(f"    全部迭代次数模型: R²={test_metrics_full[' R2']:.4f}, RMSE={test_metrics_full[' RMSE']:.3f}")
    
    # 选择测试集性能更好的模型
    if test_metrics_full[' R2'] > test_metrics[' R2']:
        print(f"  → 全部迭代次数模型在测试集上表现更好，但需注意过拟合风险")
        print(f"  → 当前使用：最佳迭代次数模型（更保守，泛化能力更可靠）")
    else:
        print(f"  → 最佳迭代次数模型在测试集上表现更好，验证了策略选择的正确性")
    
    print("\n最终模型训练和测试指标:")
    print(f"(使用Fold {best_result['fold']}的最佳超参数，在所有非测试数据上训练)")
    metrics_data = {
        'R2': [train_metrics[' R2'], test_metrics[' R2']],
        'R': [train_metrics[' R'], test_metrics[' R']],
        'MAE': [train_metrics[' MAE'], test_metrics[' MAE']],
        'MSE': [train_metrics[' MSE'], test_metrics[' MSE']],
        'RMSE': [train_metrics[' RMSE'], test_metrics[' RMSE']],
        'MAPE (%)': [train_metrics[' MAPE'], test_metrics[' MAPE']]
    }
    metrics_df = pd.DataFrame(metrics_data)
    metrics_df['Set'] = ['Training (S1+2+3)', f'Testing ({len(X_test)} samples)']
    metrics_df = metrics_df.set_index('Set')
    metrics_df = metrics_df.round({'MAPE (%)': 2, 'R2': 4, 'R': 4, 'MAE': 4, 'MSE': 4, 'RMSE': 4})
    print(metrics_df.to_string())
    
    # 对比说明
    print(f"\n对比说明:")
    print(f"  - Fold {best_result['fold']} 训练集 (subset1+subset3): R²={best_result['train_metrics']['Train R2']:.4f}, RMSE={best_result['train_metrics']['Train RMSE']:.3f}")
    print(f"  - Fold {best_result['fold']} 测试集: R²={best_result['test_metrics']['Test R2']:.4f}, RMSE={best_result['test_metrics']['Test RMSE']:.3f}")
    print(f"  - 最终模型训练集 (subset1+subset2+subset3): R²={train_metrics[' R2']:.4f}, RMSE={train_metrics[' RMSE']:.3f}")
    print(f"  - 最终模型测试集: R²={test_metrics[' R2']:.4f}, RMSE={test_metrics[' RMSE']:.3f}")
    
    # 6. 模型和结果保存
    model_save_path = os.path.join(SAVE_ROOT, 'lightgbm_final_model.joblib')
    joblib.dump(final_model, model_save_path)
    print(f"\n模型架构 (LightGBM) 已保存至: {model_save_path}")
    
    results_dir = os.path.join(SAVE_ROOT)
    plot_results(y_test, y_test_final_pred, results_dir, prefix="Final_Test")
    print(f"最终结果图已保存至: {results_dir}")

if __name__ == "__main__":
    main_process()
```

## 主要修改内容：

### 1. **导入包替换**
- 将 `import xgboost as xgb` 改为 `import lightgbm as lgb`
- 将保存路径从 `XGBoost` 改为 `LightGBM`

### 2. **参数空间调整**
将XGBoost特有的参数改为LightGBM参数：
- `max_depth` → `max_depth` 和 `num_leaves`
- `min_child_weight` → `min_child_samples`
- `gamma` 移除（LightGBM使用 `min_gain_to_split` 但这里未使用）
- 添加 `num_leaves` 参数控制树复杂度

### 3. **模型训练函数重写**
- `train_xgboost` → `train_lightgbm`
- 使用 `lgb.LGBMRegressor` 替代 `xgb.XGBRegressor`
- 调整early stopping和回调函数的使用方式
- 修改训练历史记录的处理逻辑

### 4. **优化函数调整**
- `optimize_xgboost` → `optimize_lightgbm`
- 目标函数中使用LightGBM参数空间

### 5. **模型保存**
- 模型文件名从 `xgboost_final_model.joblib` 改为 `lightgbm_final_model.joblib`

## LightGBM优势说明：

1. **训练速度更快**：基于直方图的算法，比XGBoost更快
2. **内存消耗更低**：对大数据集更友好
3. **处理类别特征**：原生支持类别特征处理
4. **leaf-wise生长**：可能获得更好的精度

这个修改后的版本保持了原有XGBoost版本的所有功能特性，包括超参数搜索、学习曲线监控、早停机制等，只是将底层算法从XGBoost替换为LightGBM。

---
