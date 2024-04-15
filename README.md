# LLM Prompt Recovery

[Kaggle](https://www.kaggle.com/competitions/llm-prompt-recovery/data)

Which clues appear only in the rewrite?

Какие признаки появились только после переписывания текста?

All results are local. No Kaggle submission was made.

Все результаты получены локально. Прогнозы на Kaggle не отправлялись.

[Notebook / Ноутбук](study.ipynb) · [Results / Результаты](trials.json)

**Diagnostic cases / Проверочные примеры**

The single labelled pair reappears in the public test file. There is no independent split. The predictor never reads the reference instruction. It tracks changes in length, formatting and vocabulary, then selects an English instruction. The table counts correct style labels on 12 handcrafted development cases. The last row uses six different cases. Neither test measures semantic similarity to hidden prompts.

Единственная размеченная пара повторяется в открытом тесте. Независимой выборки нет. Алгоритм не использует эталонную инструкцию. Он сравнивает длину, форматирование и лексику двух текстов, затем подбирает инструкцию на английском. В таблице указано число верно распознанных стилей на 12 придуманных примерах. В последней строке проверяются шесть других случаев. Эти тесты не измеряют семантическую близость к скрытым промптам.

Ignoring markers already in the source fixed four false alarms. The extra cases expose two blind spots, “Avast” and fully spelled out question and answer labels. Test IDs come from the live input because the sample ID differs.

Сравнение с исходным текстом устранило четыре ложных срабатывания. Два промаха на дополнительных примерах вызвали слово «Avast» и полные подписи «Question» и «Answer». Идентификаторы беру из теста, поскольку в шаблоне указан другой ID.

| Trial / Опыт | Cases / Примеры |
| --- | ---: |
| constant | 5/12 |
| length | 6/12 |
| layout | 8/12 |
| styles | 8/12 |
| contrast | 12/12 |
| challenge | 4/6 |

## Reproduce / Повторить

Extract the linked competition archive into `data/`. Run with Python 3.12 from the repository root. The hashes identify the supplied snapshot. Later revisions may differ.

Распакуйте архив по ссылке в `data/`. Запускайте из корня проекта с Python 3.12. Контрольные суммы относятся к использованной версии архива и могут отличаться при обновлении данных.

```bash
python -m pip install -r requirements.txt
python check_inputs.py
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python train.py
python check_submission.py
diff trials.json output/trials.json
```

Local output / Локальные файлы — `output/submission.csv`, `output/trials.json`.

Git author and committer dates were reconstructed retrospectively to reflect a 2024 study schedule.
