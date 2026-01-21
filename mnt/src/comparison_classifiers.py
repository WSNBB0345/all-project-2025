
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
from knn_classifier import KNN
from preprocess import preprocess_data, load_data

def evaluate_model(model, X_test, y_test, model_name):
    y_pred = model.predict(X_test)
    print(f"{model_name} 结果:")
    print(f"准确率: {accuracy_score(y_test, y_pred)}")
    print("分类报告:")
    print(classification_report(y_test, y_pred))
    print("混淆矩阵:")
    cm = confusion_matrix(y_test, y_pred)
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
    plt.title(f'{model_name} 混淆矩阵')
    plt.show()

def run():
    data = load_data('data/diabetes.csv')
    X_train, X_test, y_train, y_test = preprocess_data(data)

    knn = KNN(k=5)
    knn.fit(X_train, y_train)
    evaluate_model(knn, X_test, y_test, '自定义 KNN')

    knn_sklearn = KNeighborsClassifier(n_neighbors=5)
    knn_sklearn.fit(X_train, y_train)
    evaluate_model(knn_sklearn, X_test, y_test, 'Sklearn KNN')

    dt = DecisionTreeClassifier(random_state=42)
    dt.fit(X_train, y_train)
    evaluate_model(dt, X_test, y_test, '决策树')

    svm = SVC(random_state=42)
    svm.fit(X_train, y_train)
    evaluate_model(svm, X_test, y_test, '支持向量机')

    nb = GaussianNB()
    nb.fit(X_train, y_train)
    evaluate_model(nb, X_test, y_test, '朴素贝叶斯')

    nn = MLPClassifier(random_state=42)
    nn.fit(X_train, y_train)
    evaluate_model(nn, X_test, y_test, '神经网络')

if __name__ == '__main__':
    run()
