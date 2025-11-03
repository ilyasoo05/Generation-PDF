import pandas as pd
from typing import Dict, Any, List

LANG = {
    'fr': {
        'report_title': 'Rapport de synthèse',
        'column': 'Colonne',
        'type': 'Type',
        'dates': 'Dates',
        'numbers': 'Nombres',
        'texts': 'Textes',
        'range': 'Période',
        'sum': 'Somme',
        'unique_values': 'Valeurs uniques',
        'count': 'Occurrences',
        'from_to': 'du {min} au {max}',
        'empty_column': 'Colonne vide',
    },
    'en': {
        'report_title': 'Summary Report',
        'column': 'Column',
        'type': 'Type',
        'dates': 'Dates',
        'numbers': 'Numbers',
        'texts': 'Texts',
        'range': 'Date range',
        'sum': 'Sum',
        'unique_values': 'Unique values',
        'count': 'Count',
        'from_to': 'from {min} to {max}',
        'empty_column': 'Empty column',
    }
}

def _fmt_date(d) -> str:
    return d.strftime('%d/%m/%Y')

def detect_and_summarize(df: pd.DataFrame, lang: str = 'fr') -> Dict[str, Any]:
    labels = LANG.get(lang, LANG['fr'])
    summary: Dict[str, Any] = {
        'title': labels['report_title'],
        'columns': []
    }

    for col in df.columns:
        ser = df[col]
        non_na = ser.dropna()
        if non_na.empty:
            summary['columns'].append({
                'name': str(col),
                'type': 'empty',
                'label': labels['empty_column']
            })
            continue

        num = pd.to_numeric(ser, errors='coerce')
        num_valid_ratio = num.notna().sum() / len(ser)
        if num_valid_ratio >= 0.60 and num.notna().sum() >= 1:
            the_sum = round(float(num.sum()), 2)
            result = {
                'kind': 'numbers',
                'sum': the_sum
            }
            summary['columns'].append({'name': str(col), 'type': 'numbers', 'label': labels['numbers'], 'result': result})
            continue

        dt = pd.to_datetime(ser, errors='coerce', dayfirst=True, utc=False)
        dt_valid_ratio = dt.notna().sum() / len(ser)
        if dt_valid_ratio >= 0.60 and dt.notna().sum() >= 2:
            min_dt = dt.min()
            max_dt = dt.max()
            result = {
                'kind': 'dates',
                'range_text': labels['from_to'].format(min=_fmt_date(min_dt), max=_fmt_date(max_dt)),
                'min': _fmt_date(min_dt),
                'max': _fmt_date(max_dt)
            }
            summary['columns'].append({'name': str(col), 'type': 'dates', 'label': labels['dates'], 'result': result})
            continue

        txt = ser.astype(str).fillna('').str.strip()
        counts = txt[txt != ''].value_counts().reset_index()
        counts.columns = ['value', 'count']
        values: List[Dict[str, Any]] = [{'value': str(row['value']), 'count': int(row['count'])} for _, row in counts.iterrows()]

        result = {
            'kind': 'texts',
            'values': values
        }
        summary['columns'].append({'name': str(col), 'type': 'texts', 'label': labels['texts'], 'result': result})

    return summary
