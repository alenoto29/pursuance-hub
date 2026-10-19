"""T0: deterministic code, no LLM.

HANDLERS[class] (prompt, job_class) -> output or None (None = "can't do it", go to T1).
COMPUTE[name] (data, job_class) -> output: the numbers are computed here, never by a model.
"""
import json
import re


class ComputeError(Exception):
    pass


def parse_json_object(text):
    """First JSON object in a text (tolerates ``` fences and prose around it), or None."""
    s = re.sub(r'^```(?:json)?\s*|\s*```$', '', (text or '').strip())
    dec = json.JSONDecoder()
    for i, ch in enumerate(s):
        if ch == '{':
            try:
                obj, _ = dec.raw_decode(s[i:])
            except ValueError:
                continue
            if isinstance(obj, dict):
                return obj
    return None


def extract(prompt, jc):
    """The JSON the job asks for is already in the text: return it as is.

    Only for classes that name their required keys: without them T0 can't tell "the JSON is
    already here" from "transform this JSON", so the job goes to a model.
    """
    if not jc.keys:
        return None
    obj = parse_json_object(prompt)
    if obj is None or any(k not in obj for k in jc.keys):
        return None
    return json.dumps(obj, ensure_ascii=False)


def _number(v):
    if isinstance(v, bool):
        raise ComputeError('valore booleano, atteso un numero')
    if isinstance(v, (int, float)):
        return v
    s = v.strip() if isinstance(v, str) else ''
    if re.fullmatch(r'-?\d+(?:[.,]\d+)?', s):
        return float(s.replace(',', '.'))
    if re.fullmatch(r'-?\d{1,3}(?:\.\d{3})+(?:,\d+)?', s):   # Italian thousands: 1.234,50
        return float(s.replace('.', '').replace(',', '.'))
    raise ComputeError(f'valore non numerico: {v!r}')


def sum_fields(data, jc):
    """Example compute handler: adds up the class `keys` extracted by the model."""
    values = {k: _number(data[k]) for k in jc.keys}
    total = sum(values.values())
    return json.dumps({**values, 'total': round(total, 10)}, ensure_ascii=False)


HANDLERS = {'extract': extract}
COMPUTE = {'sum_fields': sum_fields}
