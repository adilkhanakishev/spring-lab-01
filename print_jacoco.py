import csv

with open('C:/Users/Asus/Desktop/spring-lab-01/target/site/jacoco/jacoco.csv') as f:
    r = csv.DictReader(f)
    print(f"{'Class':<28} {'Line Covered':<14} {'Line %':<10} {'Branch Covered':<16} {'Branch %':<10}")
    print("-" * 80)
    for row in r:
        if 'task' in row['PACKAGE']:
            cov = int(row['LINE_COVERED'])
            miss = int(row['LINE_MISSED'])
            total = cov + miss
            pct = cov / total * 100 if total > 0 else 100
            bcov = int(row['BRANCH_COVERED'])
            bmiss = int(row['BRANCH_MISSED'])
            btotal = bcov + bmiss
            bpct = bcov / btotal * 100 if btotal > 0 else 100
            print(f"{row['CLASS']:<28} {cov}/{total:<12} {pct:>5.1f}%    {bcov}/{btotal:<14} {bpct:>5.1f}%")
