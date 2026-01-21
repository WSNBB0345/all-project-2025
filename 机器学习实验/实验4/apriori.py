from itertools import combinations

def create_C1(dataset):
    C1 = set()
    for transaction in dataset:
        for item in transaction:
            C1.add(frozenset([item]))
    return C1

def scan_dataset(dataset, candidates, min_support):
    item_count = {}
    for transaction in dataset:
        for candidate in candidates:
            if candidate.issubset(transaction):
                item_count[candidate] = item_count.get(candidate, 0) + 1

    num_transactions = len(dataset)
    frequent_items = set()
    support_data = {}

    for item, count in item_count.items():
        support = count / num_transactions
        if support >= min_support:
            frequent_items.add(item)
        support_data[item] = support

    return frequent_items, support_data

def apriori_gen(freq_sets, k):
    candidates = set()
    freq_list = list(freq_sets)
    for i in range(len(freq_list)):
        for j in range(i + 1, len(freq_list)):
            L1 = list(freq_list[i])[:k - 2]
            L2 = list(freq_list[j])[:k - 2]
            if sorted(L1) == sorted(L2):
                candidates.add(freq_list[i] | freq_list[j])
    return candidates

def apriori(dataset, min_support):
    C1 = create_C1(dataset)
    L1, support_data = scan_dataset(dataset, C1, min_support)
    L = [L1]
    k = 2
    while len(L[k - 2]) > 0:
        Ck = apriori_gen(L[k - 2], k)
        Lk, supK = scan_dataset(dataset, Ck, min_support)
        support_data.update(supK)
        L.append(Lk)
        k += 1
    return L, support_data

def generate_rules(L, support_data, min_confidence):
    rules = []
    for i in range(1, len(L)):
        for freq_set in L[i]:
            for r in range(1, len(freq_set)):
                for antecedent in combinations(freq_set, r):
                    antecedent = frozenset(antecedent)
                    consequent = freq_set - antecedent
                    if consequent:
                        confidence = support_data[freq_set] / support_data[antecedent]
                        if confidence >= min_confidence:
                            rules.append((antecedent, consequent, confidence))
    return rules
