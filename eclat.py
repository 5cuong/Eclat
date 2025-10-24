import numpy as np
import itertools
import pandas as pd
import sys

np.random.seed(1)
kot = 0
FreqItems = dict()
support = dict()

def eclat(prefix, items, dict_id):
    global minsup
    while items:
        i, itids = items.pop()
        isupp = len(itids)
        if isupp >= minsup:
            FreqItems[frozenset(prefix + [i])] = isupp
            suffix = []
            for j, ojtids in items:
                jtids = itids & ojtids
                if len(jtids) >= minsup:
                    suffix.append((j, jtids))
            dict_id += 1
            eclat(prefix + [i], sorted(suffix, key=lambda item: len(item[1]), reverse=True), dict_id)

def rules(FreqItems, confidence, total_trans):
    Rules = []
    cnt = 0
    for items, support in FreqItems.items():
        if len(items) > 1:
            all_perms = list(itertools.permutations(items, len(items)))
            for lst in all_perms:
                antecedent = lst[:len(lst) - 1]
                consequent = lst[-1:]
                conf_fraction = float(FreqItems[frozenset(items)] / FreqItems[frozenset(antecedent)])
                conf = conf_fraction * 100  # Giữ % để khớp confidence=75
                if conf >= confidence:
                    cnt += 1
                    supp_cons = FreqItems[frozenset(consequent)]
                    lift = conf_fraction / (supp_cons / total_trans)  
                    if lift >= 1:
                        Rules.append((antecedent, consequent, support, conf, lift))
    print('Found %d Rules ' % (cnt))
    return Rules

def getantecendent(FreqItems, confidence, total_trans):
    ant = []
    cnt = 0
    for items, support in FreqItems.items():
        if len(items) > 1:
            all_perms = list(itertools.permutations(items, len(items)))
            for lst in all_perms:
                antecedent = lst[:len(lst) - 1]
                consequent = lst[-1:]
                conf_fraction = float(FreqItems[frozenset(items)] / FreqItems[frozenset(antecedent)])
                conf = conf_fraction * 100
                if conf >= confidence:
                    cnt += 1
                    supp_cons = FreqItems[frozenset(consequent)]
                    lift = conf_fraction / (supp_cons / total_trans)
                    if lift >= 1:
                        ant.append(antecedent)  
    print('Print %d attributes' % (cnt))
    return ant

def print_Frequent_Itemsets(output_FreqItems, FreqItems):
    with open(output_FreqItems, 'w+') as file:
        for item, support in FreqItems.items():
            file.write(" {} : {} \n".format(list(item), round(support, 4)))

def print_Rules(output_Rules, Rules):
    with open(output_Rules, 'w+') as file:
        for a, b, supp, conf, lift in sorted(Rules):
            file.write("{} ==> {} support: {} confidence: {} lift: {}\n".format(a, b, round(supp, 4), round(conf, 4), round(lift, 4)))

def print_Antecendent(ant):
    with open('output_antecendent.csv', 'w+') as file:
        for a in sorted(ant):
            file.write("{}\n".format(a))  

def Read_Data(filename, delimiter=' '):
    data = {}
    trans = 0
    with open(filename, 'r', encoding="utf8") as f:
        for row in f:
            trans += 1
            split_row = row.strip().split(delimiter)
            # Bỏ số đầu nếu là digit (như trong input.txt)
            if split_row and split_row[0].isdigit():
                items = split_row[1:]
            else:
                items = split_row
            for item in items:
                if item:  # Bỏ item rỗng
                    if item not in data:
                        data[item] = set()
                    data[item].add(trans)
    return data, trans

if __name__ == "__main__":
    # Hỗ trợ command line args như README
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
        minsup = int(sys.argv[2])
        confidence = float(sys.argv[3]) * 100 if float(sys.argv[3]) < 1 else float(sys.argv[3])  # Nếu <1, giả sử fraction, chuyển %
        output_FreqItems = sys.argv[4]
        output_Rules = sys.argv[5]
        delimiter = ' '  # Default space cho input.txt
    else:
        # Hardcode nếu không args
        input_file = 'input.txt'
        minsup = 3  
        confidence = 75  
        output_FreqItems = 'output_freqitems.csv'
        output_Rules = 'output_rule.csv'
        delimiter = ' '

    dict_id = 0
    data, total_trans = Read_Data(input_file, delimiter)
    data.pop("\n", None)
    data.pop("", None)
    print('finished reading data..... \n Starting mining .....')
    eclat([], sorted(data.items(), key=lambda item: len(item[1]), reverse=True), dict_id)
    print('found %d Frequent items' % len(FreqItems))
    Rules = rules(FreqItems, confidence, total_trans)
    print('Writing Rules .....')

    print_Frequent_Itemsets(output_FreqItems, FreqItems)
    print_Rules(output_Rules, Rules)
    Antecendent = getantecendent(FreqItems, confidence, total_trans)
    print_Antecendent(Antecendent)
    
    # Sửa flatten và xử lý rỗng
    all_items = [item for ante in Antecendent for item in ante] if Antecendent else []
    Ant1d = np.array(all_items)
    
    count = np.array(Ant1d)
    unique, counts = np.unique(count, return_counts=True)
    dict(zip(unique, counts))
    counted = np.stack((unique, counts), axis=1)
    with open('candidate.csv', 'w') as appendFile:
        for i in range(len(counted)):
            appendFile.write(str(unique[i]) + ";" + str(counts[i]) + "\n")  
    
    df = pd.DataFrame(counted, columns=['word', 'counter'])
    df["counter"] = pd.to_numeric(df["counter"])
    sortcounted = df.sort_values(["counter"], axis=0, ascending=[False])
    elimcounted = sortcounted.drop(sortcounted[sortcounted['counter'] < 2].index)
    
    listfrequent = list(elimcounted.iloc[:, 0].values)