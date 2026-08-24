# [DeepSeek] 对话记录: BP神经网络Python实现示例

- **平台 / 应用**: `DeepSeek`
- **会话 ID**: `d4ea431b-3915-496a-b107-ea3b9d448f26`
- **创建时间 (UTC+8)**: 2025-12-02 20:29:41
- **更新时间 (UTC+8)**: 2025-12-02 20:32:28
- **使用模型**: `deepseek-reasoner`
- **消息块数**: 3

---

## 👤 用户提问 (2025-12-02 20:29:43)

帮我实现一个BPANN的py示例

---

<details><summary><b>🧠 深度思考过程 (点击展开)</b></summary>
> 💭 *deepseek-reasoner 思考记录:*
我们将使用一个简单的BP神经网络示例，包含一个隐藏层。我们将使用numpy库来实现。
 步骤：
 1. 初始化网络参数（输入层、隐藏层、输出层的尺寸，权重和偏置）
 2. 前向传播
 3. 计算损失
 4. 反向传播
 5. 更新参数（梯度下降）

 我们将使用一个简单的数据集（如XOR问题）来测试。

 注意：为了简单起见，我们使用sigmoid作为激活函数，并使用均方误差作为损失函数。
 但是，对于二分类问题，使用交叉熵损失和sigmoid输出更常见，但这里为了示例的简洁性，我们使用均方误差。

 我们将实现一个3层网络（输入层、隐藏层、输出层）。
</details>

## 🤖 DeepSeek 回答 (2025-12-02 20:29:43)

我来为您实现一个完整的BP神经网络（反向传播神经网络）示例。这个实现包含多层网络、激活函数、训练和预测功能。

```python
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import make_moons, make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

class BPANN:
    """
    反向传播神经网络（BPANN）实现
    支持多隐藏层、多种激活函数
    """
    
    def __init__(self, layer_sizes, activation='relu', learning_rate=0.01, 
                 random_state=42):
        """
        初始化神经网络
        
        参数:
        ----------
        layer_sizes : list
            每层神经元数量，例如 [input_size, hidden1_size, ..., output_size]
        activation : str
            激活函数: 'sigmoid', 'tanh', 'relu', 'leaky_relu'
        learning_rate : float
            学习率
        random_state : int
            随机种子
        """
        np.random.seed(random_state)
        self.layer_sizes = layer_sizes
        self.activation = activation
        self.learning_rate = learning_rate
        self.L = len(layer_sizes) - 1  # 层数（不包括输入层）
        
        # 初始化权重和偏置
        self.weights = []
        self.biases = []
        
        for i in range(self.L):
            # He初始化，适合ReLU
            if activation == 'relu' or activation == 'leaky_relu':
                scale = np.sqrt(2.0 / layer_sizes[i])
            else:
                scale = np.sqrt(1.0 / layer_sizes[i])
                
            w = np.random.randn(layer_sizes[i], layer_sizes[i+1]) * scale
            b = np.zeros((1, layer_sizes[i+1]))
            
            self.weights.append(w)
            self.biases.append(b)
            
        # 存储中间结果用于反向传播
        self.z_values = []
        self.a_values = []
        
    def _activation_func(self, z, derivative=False):
        """激活函数及其导数"""
        if self.activation == 'sigmoid':
            if derivative:
                s = 1 / (1 + np.exp(-z))
                return s * (1 - s)
            return 1 / (1 + np.exp(-z))
            
        elif self.activation == 'tanh':
            if derivative:
                return 1 - np.tanh(z)**2
            return np.tanh(z)
            
        elif self.activation == 'relu':
            if derivative:
                return np.where(z > 0, 1, 0)
            return np.maximum(0, z)
            
        elif self.activation == 'leaky_relu':
            if derivative:
                return np.where(z > 0, 1, 0.01)
            return np.where(z > 0, z, 0.01 * z)
            
        else:
            raise ValueError(f"不支持的激活函数: {self.activation}")
    
    def _softmax(self, z):
        """Softmax函数，用于多分类输出层"""
        exp_z = np.exp(z - np.max(z, axis=1, keepdims=True))
        return exp_z / np.sum(exp_z, axis=1, keepdims=True)
    
    def forward(self, X):
        """前向传播"""
        self.z_values = []
        self.a_values = [X]  # 第一层是输入
        
        a = X
        for i in range(self.L):
            # 线性变换
            z = np.dot(a, self.weights[i]) + self.biases[i]
            self.z_values.append(z)
            
            # 激活函数（输出层使用softmax）
            if i == self.L - 1:
                a = self._softmax(z)
            else:
                a = self._activation_func(z)
                
            self.a_values.append(a)
            
        return a
    
    def backward(self, X, y, output):
        """反向传播"""
        m = X.shape[0]
        
        # 计算输出层的误差
        if y.ndim == 1:  # 如果是单标签，转换为one-hot
            y_onehot = np.zeros((m, self.layer_sizes[-1]))
            y_onehot[np.arange(m), y] = 1
        else:
            y_onehot = y
            
        # 输出层误差（使用交叉熵损失的梯度）
        dz = output - y_onehot
        dw = np.dot(self.a_values[-2].T, dz) / m
        db = np.sum(dz, axis=0, keepdims=True) / m
        
        # 更新输出层权重
        self.weights[-1] -= self.learning_rate * dw
        self.biases[-1] -= self.learning_rate * db
        
        # 反向传播到隐藏层
        for l in range(self.L - 2, -1, -1):
            # 计算当前层的误差
            da = np.dot(dz, self.weights[l+1].T)
            dz = da * self._activation_func(self.z_values[l], derivative=True)
            
            # 计算梯度
            dw = np.dot(self.a_values[l].T, dz) / m
            db = np.sum(dz, axis=0, keepdims=True) / m
            
            # 更新权重
            self.weights[l] -= self.learning_rate * dw
            self.biases[l] -= self.learning_rate * db
    
    def compute_loss(self, y_pred, y_true):
        """计算交叉熵损失"""
        m = y_true.shape[0]
        
        if y_true.ndim == 1:  # 如果是单标签
            log_likelihood = -np.log(y_pred[np.arange(m), y_true] + 1e-8)
        else:  # 如果是one-hot
            log_likelihood = -np.sum(y_true * np.log(y_pred + 1e-8))
            
        loss = np.sum(log_likelihood) / m
        return loss
    
    def compute_accuracy(self, y_pred, y_true):
        """计算准确率"""
        if y_true.ndim == 2:  # 如果是one-hot
            y_true = np.argmax(y_true, axis=1)
            
        y_pred_labels = np.argmax(y_pred, axis=1)
        accuracy = np.mean(y_pred_labels == y_true)
        return accuracy
    
    def train(self, X_train, y_train, X_val=None, y_val=None, 
              epochs=1000, batch_size=32, verbose=True):
        """
        训练神经网络
        
        参数:
        ----------
        X_train, y_train : 训练数据
        X_val, y_val : 验证数据（可选）
        epochs : int, 训练轮数
        batch_size : int, 批大小
        verbose : bool, 是否打印训练过程
        """
        n_samples = X_train.shape[0]
        train_losses = []
        val_losses = []
        train_accuracies = []
        val_accuracies = []
        
        for epoch in range(epochs):
            # 随机打乱数据
            indices = np.random.permutation(n_samples)
            X_shuffled = X_train[indices]
            y_shuffled = y_train[indices]
            
            # 小批量梯度下降
            for i in range(0, n_samples, batch_size):
                X_batch = X_shuffled[i:i+batch_size]
                y_batch = y_shuffled[i:i+batch_size]
                
                # 前向传播
                output = self.forward(X_batch)
                
                # 反向传播
                self.backward(X_batch, y_batch, output)
            
            # 计算训练集上的损失和准确率
            train_output = self.forward(X_train)
            train_loss = self.compute_loss(train_output, y_train)
            train_accuracy = self.compute_accuracy(train_output, y_train)
            
            train_losses.append(train_loss)
            train_accuracies.append(train_accuracy)
            
            # 计算验证集上的损失和准确率（如果提供了验证集）
            if X_val is not None and y_val is not None:
                val_output = self.forward(X_val)
                val_loss = self.compute_loss(val_output, y_val)
                val_accuracy = self.compute_accuracy(val_output, y_val)
                
                val_losses.append(val_loss)
                val_accuracies.append(val_accuracy)
                
                if verbose and epoch % 100 == 0:
                    print(f"Epoch {epoch}: Train Loss = {train_loss:.4f}, "
                          f"Train Acc = {train_accuracy:.4f}, "
                          f"Val Loss = {val_loss:.4f}, "
                          f"Val Acc = {val_accuracy:.4f}")
            else:
                if verbose and epoch % 100 == 0:
                    print(f"Epoch {epoch}: Train Loss = {train_loss:.4f}, "
                          f"Train Acc = {train_accuracy:.4f}")
        
        history = {
            'train_loss': train_losses,
            'train_accuracy': train_accuracies
        }
        
        if X_val is not None:
            history['val_loss'] = val_losses
            history['val_accuracy'] = val_accuracies
            
        return history
    
    def predict(self, X):
        """预测"""
        output = self.forward(X)
        return np.argmax(output, axis=1)
    
    def predict_proba(self, X):
        """预测概率"""
        return self.forward(X)


# 示例1：二分类问题（月牙形数据集）
def example_binary_classification():
    """二分类问题示例"""
    print("=" * 60)
    print("示例1：二分类问题（月牙形数据集）")
    print("=" * 60)
    
    # 生成月牙形数据集
    X, y = make_moons(n_samples=1000, noise=0.2, random_state=42)
    
    # 划分训练集和测试集
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # 标准化
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)
    
    # 创建神经网络 [输入层2个神经元, 隐藏层10个神经元, 隐藏层5个神经元, 输出层2个神经元]
    nn = BPANN(
        layer_sizes=[2, 10, 5, 2],
        activation='relu',
        learning_rate=0.01,
        random_state=42
    )
    
    # 训练神经网络
    print("\n开始训练神经网络...")
    history = nn.train(
        X_train, y_train,
        epochs=1000,
        batch_size=32,
        verbose=True
    )
    
    # 在测试集上评估
    y_pred = nn.predict(X_test)
    accuracy = np.mean(y_pred == y_test)
    print(f"\n测试集准确率: {accuracy:.4f}")
    
    # 可视化结果
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    
    # 1. 损失曲线
    axes[0].plot(history['train_loss'], label='训练损失')
    axes[0].set_xlabel('Epoch')
    axes[0].set_ylabel('Loss')
    axes[0].set_title('训练损失曲线')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # 2. 准确率曲线
    axes[1].plot(history['train_accuracy'], label='训练准确率', color='orange')
    axes[1].set_xlabel('Epoch')
    axes[1].set_ylabel('Accuracy')
    axes[1].set_title('训练准确率曲线')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    
    # 3. 决策边界
    h = 0.02
    x_min, x_max = X[:, 0].min() - 1, X[:, 0].max() + 1
    y_min, y_max = X[:, 1].min() - 1, X[:, 1].max() + 1
    xx, yy = np.meshgrid(np.arange(x_min, x_max, h),
                         np.arange(y_min, y_max, h))
    
    # 标准化网格数据
    grid_scaled = scaler.transform(np.c_[xx.ravel(), yy.ravel()])
    Z = nn.predict(grid_scaled)
    Z = Z.reshape(xx.shape)
    
    axes[2].contourf(xx, yy, Z, alpha=0.3, cmap=plt.cm.RdYlBu)
    axes[2].scatter(X_test[:, 0], X_test[:, 1], c=y_test, 
                   edgecolors='k', cmap=plt.cm.RdYlBu)
    axes[2].set_xlabel('Feature 1')
    axes[2].set_ylabel('Feature 2')
    axes[2].set_title('决策边界')
    
    plt.tight_layout()
    plt.show()


# 示例2：多分类问题
def example_multiclass_classification():
    """多分类问题示例"""
    print("\n" + "=" * 60)
    print("示例2：多分类问题（4类数据集）")
    print("=" * 60)
    
    # 生成多分类数据集
    X, y = make_classification(
        n_samples=1500,
        n_features=10,
        n_informative=8,
        n_redundant=2,
        n_classes=4,
        n_clusters_per_class=2,
        random_state=42
    )
    
    # 划分训练集、验证集和测试集
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.3, random_state=42
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.5, random_state=42
    )
    
    # 标准化
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_val = scaler.transform(X_val)
    X_test = scaler.transform(X_test)
    
    # 创建神经网络 [输入层10个神经元, 隐藏层16个神经元, 隐藏层8个神经元, 输出层4个神经元]
    nn = BPANN(
        layer_sizes=[10, 16, 8, 4],
        activation='tanh',
        learning_rate=0.005,
        random_state=42
    )
    
    # 训练神经网络（使用验证集）
    print("\n开始训练神经网络（带验证集）...")
    history = nn.train(
        X_train, y_train,
        X_val=X_val, y_val=y_val,
        epochs=800,
        batch_size=64,
        verbose=True
    )
    
    # 在测试集上评估
    y_pred = nn.predict(X_test)
    accuracy = np.mean(y_pred == y_test)
    print(f"\n测试集准确率: {accuracy:.4f}")
    
    # 输出每个类别的准确率
    print("\n每个类别的准确率:")
    for i in range(4):
        mask = y_test == i
        if np.sum(mask) > 0:
            class_acc = np.mean(y_pred[mask] == y_test[mask])
            print(f"  类别 {i}: {class_acc:.4f}")
    
    # 可视化训练历史
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    
    # 损失曲线
    axes[0].plot(history['train_loss'], label='训练损失')
    axes[0].plot(history['val_loss'], label='验证损失')
    axes[0].set_xlabel('Epoch')
    axes[0].set_ylabel('Loss')
    axes[0].set_title('损失曲线')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # 准确率曲线
    axes[1].plot(history['train_accuracy'], label='训练准确率')
    axes[1].plot(history['val_accuracy'], label='验证准确率')
    axes[1].set_xlabel('Epoch')
    axes[1].set_ylabel('Accuracy')
    axes[1].set_title('准确率曲线')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()


# 示例3：比较不同激活函数
def example_compare_activations():
    """比较不同激活函数的性能"""
    print("\n" + "=" * 60)
    print("示例3：比较不同激活函数")
    print("=" * 60)
    
    # 生成简单数据集
    X, y = make_classification(
        n_samples=1000,
        n_features=5,
        n_informative=5,
        n_redundant=0,
        n_classes=2,
        random_state=42
    )
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)
    
    activations = ['sigmoid', 'tanh', 'relu', 'leaky_relu']
    results = {}
    
    for activation in activations:
        print(f"\n训练使用 {activation} 激活函数的神经网络...")
        
        nn = BPANN(
            layer_sizes=[5, 8, 4, 2],
            activation=activation,
            learning_rate=0.01,
            random_state=42
        )
        
        history = nn.train(
            X_train, y_train,
            epochs=500,
            batch_size=32,
            verbose=False
        )
        
        y_pred = nn.predict(X_test)
        accuracy = np.mean(y_pred == y_test)
        results[activation] = {
            'accuracy': accuracy,
            'final_loss': history['train_loss'][-1],
            'final_acc': history['train_accuracy'][-1]
        }
        
        print(f"  测试准确率: {accuracy:.4f}")
    
    # 显示比较结果
    print("\n" + "-" * 50)
    print("激活函数比较结果:")
    print("-" * 50)
    for activation, result in results.items():
        print(f"{activation:12s} | 测试准确率: {result['accuracy']:.4f} | "
              f"最终训练损失: {result['final_loss']:.4f} | "
              f"最终训练准确率: {result['final_acc']:.4f}")


# 运行示例
if __name__ == "__main__":
    print("BP神经网络（BPANN）实现示例")
    print("包含：二分类、多分类、激活函数比较")
    print("=" * 60)
    
    # 运行所有示例
    example_binary_classification()
    example_multiclass_classification()
    example_compare_activations()
    
    print("\n" + "=" * 60)
    print("所有示例运行完成！")
    print("=" * 60)
```

这个BP神经网络实现包含以下功能：

## 主要特性：

1. **灵活的神经网络架构**：
   - 支持任意数量的隐藏层
   - 多种激活函数（sigmoid、tanh、ReLU、Leaky ReLU）
   - He初始化（适合ReLU）和标准初始化

2. **完整的训练流程**：
   - 小批量梯度下降
   - 交叉熵损失函数
   - 反向传播算法
   - 训练历史记录

3. **可视化功能**：
   - 损失曲线和准确率曲线
   - 决策边界可视化
   - 多分类结果分析

## 使用示例：

1. **二分类问题**：使用月牙形数据集，展示决策边界
2. **多分类问题**：4类分类问题，包含验证集
3. **激活函数比较**：比较不同激活函数的性能

## 运行方式：

直接运行脚本即可看到三个示例的输出和可视化结果：

```python
python bpann_example.py
```

## 扩展建议：

1. **添加正则化**：可以添加L1/L2正则化防止过拟合
2. **优化器**：实现Adam、RMSprop等优化器
3. **早停法**：基于验证集性能实现早停
4. **批归一化**：添加批归一化层
5. **Dropout**：添加Dropout防止过拟合

这个实现展示了BP神经网络的核心原理，可以根据具体任务调整网络结构和超参数。

---
