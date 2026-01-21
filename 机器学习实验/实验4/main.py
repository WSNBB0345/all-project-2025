from data import load_dataset
from apriori import apriori, generate_rules

MIN_SUPPORT = 0.3
MIN_CONFIDENCE = 0.5

def main():
    dataset = load_dataset()
    L, support_data = apriori(dataset, MIN_SUPPORT)
    rules = generate_rules(L, support_data, MIN_CONFIDENCE)

    with open("output/result.txt", "w", encoding="utf-8") as f:
        f.write("频繁项集：\n")
        for level in L:
            for itemset in level:
                f.write(f"{set(itemset)} 支持度={support_data[itemset]:.2f}\n")
        f.write("\n关联规则：\n")
        for antecedent, consequent, confidence in rules:
            f.write(f"{set(antecedent)} => {set(consequent)} 置信度={confidence:.2f}\n")

    print("运行完成，结果已保存到 output/result.txt")

if __name__ == "__main__":
    main()
