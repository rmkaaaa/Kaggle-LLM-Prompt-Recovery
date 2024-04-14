import pandas as pd

s = pd.read_csv('output/submission.csv')
test = pd.read_csv('data/test.csv')
if list(s.columns) != ['id', 'rewrite_prompt'] or not s.id.equals(test.id) or not s.id.is_unique:
    raise ValueError('Unexpected columns or IDs')
if not s.rewrite_prompt.fillna('').str.strip().str.len().gt(0).all():
    raise ValueError('Missing prompt')
print(len(s), 'rows OK')
