# 导入必要的库
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

# 加载糖尿病数据集
data = pd.read_csv('diabetes.csv')

# 显示数据集的前几行
print(data.head())

# 数据预处理：将数据集拆分为特征和标签
X = data.drop('class', axis=1)
y = data['class']

# 将数据集按3:1的比例拆分为训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)

# 对数据进行标准化（归一化），以便一些模型（如KNN和SVM）能表现得更好
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# KNN分类器
knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(X_train, y_train)
y_pred_knn = knn.predict(X_test)

# 决策树分类器
dt = DecisionTreeClassifier(random_state=42)
dt.fit(X_train, y_train)
y_pred_dt = dt.predict(X_test)

# 支持向量机分类器
svm = SVC(random_state=42)
svm.fit(X_train, y_train)
y_pred_svm = svm.predict(X_test)

# 朴素贝叶斯分类器
nb = GaussianNB()
nb.fit(X_train, y_train)
y_pred_nb = nb.predict(X_test)

# 神经网络分类器
nn = MLPClassifier(random_state=42)
nn.fit(X_train, y_train)
y_pred_nn = nn.predict(X_test)

# 评估所有模型
def evaluate_model(y_test, y_pred, model_name):
    print(f"{model_name}的结果：")
    print(f"准确率：{accuracy_score(y_test, y_pred)}")
    print("分类报告：")
    print(classification_report(y_test, y_pred))
    print("混淆矩阵：")
    cm = confusion_matrix(y_test, y_pred)
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
    plt.title(f'{model_name} 混淆矩阵')
    plt.show()

# 评估每个模型的表现
evaluate_model(y_test, y_pred_knn, "KNN")
evaluate_model(y_test, y_pred_dt, "决策树")
evaluate_model(y_test, y_pred_svm, "支持向量机")
evaluate_model(y_test, y_pred_nb, "朴素贝叶斯")
evaluate_model(y_test, y_pred_nn, "神经网络")

