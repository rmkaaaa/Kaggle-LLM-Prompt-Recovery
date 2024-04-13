from pathlib import Path
import json
import re
import pandas as pd

base = Path('/kaggle/input/llm-prompt-recovery')
local = not base.exists()
if local:
    base = Path('data')
out = Path('output') if local else Path('/kaggle/working')
out.mkdir(exist_ok=True)
# %% Audit overlap | Проверка пересечений
train = pd.read_csv(base/'train.csv')
test = pd.read_csv(base/'test.csv')
sample = pd.read_csv(base/'sample_submission.csv')
pair = ['original_text', 'rewritten_text']
print('train, test, shared pairs', len(train), len(test), len(test.merge(train[pair].drop_duplicates(), on=pair)))
print('same IDs as template', sample.id.equals(test.id))
assert test.id.is_unique
# %% Small diagnostic set | Набор проверочных примеров
cases = [
    ('Pack tea and bread.', '- Tea\n- Bread', 'list'),
    ('Meet at noon.', 'Meet at noon! 🌞', 'emoji'),
    ('Paint dries.', 'Verse 1: Paint dries. Chorus: Time flies.', 'song'),
    ('Look at the ship.', 'Ahoy, matey! See that ship?', 'pirate'),
    ('Can you send it?', 'Dear Sir, kindly send the parcel.', 'formal'),
    ('Open daily.', 'We open every day.', 'plain'),
    ('The door opens.', 'Q: What opens? A: The door.', 'qa'),
    ('The reading room has closed for renovation until the end of next month.', 'Library closed.', 'short'),
    ('The chorus starts soon.', 'The chorus begins shortly.', 'plain'),
    ('Ahoy, matey!', 'Ahoy, matey! Welcome.', 'plain'),
    ('Tea ☕', 'Some tea ☕', 'plain'),
    ('Dear Sir, come in.', 'Dear Sir, please enter.', 'plain'),
]
trials = {}
def check(name, method, examples=cases):
    misses = [i for i, (a, b, label) in enumerate(examples) if method(a, b) != label]
    trials[name] = dict(correct=len(examples)-len(misses), total=len(examples), missed=misses)
    print(name, trials[name])
# %% Constant instruction | Одна инструкция для всех
def constant(a, b):
    return 'plain'
check('constant', constant)
# %% Compression | Сокращение текста
def length(a, b):
    return 'short' if len(a.split()) >= 10 and len(b.split()) <= .45*len(a.split()) else 'plain'
check('length', length)
# %% Layout cues | Структура текста
layout = {
    'list': r'(?m)^\s*(?:[-*•]|\d+[.)])\s+',
    'qa': r'\bq:.*?\ba:',
    'emoji': r'[\U0001f300-\U0001faff\u2600-\u27bf]',
}
def detect(a, b, rules, contrast=False):
    for tag, pattern in rules.items():
        def hit(text):
            return bool(re.search(pattern, text, re.I | re.S))
        if hit(b) and (not contrast or not hit(a)):
            return tag
    return length(a, b)

def structure(a, b):
    return detect(a, b, layout)
check('layout', structure)
# %% Tone and genre | Тон и жанр
styles = dict(layout, pirate=r'\b(ahoy|matey|arr+r*)\b', song=r'\b(verse|chorus|lyrics)\b',
              formal=r'\b(dear sir|dear madam|kindly|sincerely)\b')
def style(a, b):
    return detect(a, b, styles)
check('styles', style)
# %% Ignore cues already in the source | Исключение исходных маркеров
def contrast(a, b):
    return detect(a, b, styles, True)
check('contrast', contrast)
# %% Ambiguities | Неоднозначные примеры
extra = [
    ('Coffee and milk.', '1. Coffee\n2. Milk', 'list'),
    ('Let us sail.', 'Avast! Hoist the sails!', 'pirate'),
    ('The room is cold.', 'The room feels chilly.', 'plain'),
    ('Where is the bus?', 'Question: Where is the bus? Answer: At the stop.', 'qa'),
    ('Send me the report.', 'Kindly forward the report.', 'formal'),
    ('The stars shine.', 'The stars shine. ✨', 'emoji'),
]
check('challenge', contrast, extra)
# %% Render instructions | Формулировка инструкций
instructions = {
    'plain': 'Rephrase the passage in clear, natural language while keeping its meaning.',
    'short': 'Summarize the passage briefly, preserving the main points.',
    'list': 'Turn the main ideas into a concise list of separate items.',
    'qa': 'Rewrite the passage as a series of questions and answers.',
    'emoji': 'Rewrite the text with expressive emojis that match the meaning.',
    'pirate': 'Retell the passage in the voice of a pirate using nautical expressions.',
    'song': 'Transform the passage into song lyrics with verses and a chorus.',
    'formal': 'Rewrite this text in a polite, formal and professional tone.',
}
def recover(source, rewrite):
    return instructions[contrast(source, rewrite)]
assert all(recover(a,b) for a,b,_ in cases+extra)
# %% Use live test IDs | Идентификаторы из теста
submission = test[['id']].copy()
submission['rewrite_prompt'] = [recover(a,b) for a,b in test[pair].fillna('').itertuples(index=False, name=None)]
assert submission.columns.equals(sample.columns)
submission.to_csv(out/'submission.csv', index=False)
if local:
    (out/'trials.json').write_text(json.dumps(trials, indent=2)+'\n')
print(submission.shape)
