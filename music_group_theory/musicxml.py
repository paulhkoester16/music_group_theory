import copy
from fractions import Fraction

from pymusicxml import (
    Score,
    Part,
    Measure,
    Note,
    Rest,
    Duration
)
from pymusicxml.score_components import pad_with_rests

DEFAULT_COMPOSER = "Paul Koester"
_eps = 1e-8

r2d = {
    "W": 4.0,
    "H": 2.0,
    "Q": 1.0,
    "E": 0.5,
    "S": 0.25
}

def _add_dots(r2d):
    temp = {}
    for k, v in r2d.items():
        temp[k] = v
        temp[f"{k}."] = v * 1.5
        temp[f"{k}.."] = v * 1.5 * 1.5
    return temp

r2d = _add_dots(r2d)
r2d["E3"] = 1/3


def _float_to_dur(number):
    dur = number
    if _nearest_frac(number) == _nearest_frac(1/3):
        dur = Duration("eighth", tuplet_ratio=(3, 2))
    return dur


def _nearest_frac(number):
    # we have to split long notes into tied notes when durations don't map to easy musicxml durations
    # but then machine precision starts breaking things, so we basically wrap output on every arithmetic 
    # operation with this... gotta be a better way.
    return float(Fraction(number).limit_denominator())


def big_ugly_func(time_sig, cells):
    numerator = time_sig[0]
    denominator = time_sig[1]

    N = [{"note": n, "dur": r2d[d]} for cell in cells for n, d in zip(cell["melody"], cell["rhythm"])]

    for i, n in enumerate(N):
        if i == 0:
            n["global_pos"] = 0
        else:
            n["global_pos"] = _nearest_frac(N[i-1]["global_pos"] + N[i-1]["dur"])

    # numerator = N[-1]["global_pos"] + N[-1]["dur"]

    for n in N:
        m, p = divmod(n["global_pos"], numerator) 
        n["measure"] = int(m)
        n["measure_pos_start"] = _nearest_frac(p)
        n["measure_pos_end"] = _nearest_frac(p + n["dur"])

    # correct for durations that need to tie into next measure
    cnt = 0
    while max(x["measure_pos_end"] for x in N) > numerator:
        N1 = []
        for n in N:
            old_n = copy.deepcopy(n)
            if old_n["measure_pos_end"] > numerator:
                remainder = _nearest_frac(old_n["measure_pos_end"] - numerator)
                if abs(remainder) > 2*_eps:
                    old_n["dur"] = _nearest_frac(old_n["dur"] - remainder)
                    old_n["measure_pos_end"] = numerator

                    if "ties" not in old_n:
                        old_n["ties"] = "start"
                    if old_n.get("ties") in {"stop", "continue"}:
                        old_n["ties"] = "continue"

                    new_n = copy.deepcopy(n)
                    new_n["global_pos"] = _nearest_frac(old_n["global_pos"] + old_n["dur"])
                    new_n["measure"] += 1
                    new_n["measure_pos_start"] = 0.0
                    new_n["dur"] = remainder
                    new_n["measure_pos_end"] = remainder
                    if n.get("ties") in {"start", "continue"}:
                        new_n["ties"] = "continue"
                    else:
                        new_n["ties"] = "stop"
                    N1.append(new_n)
            N1.append(old_n)

        N = N1
        cnt += 1
        if cnt > 5:
            raise ValueError("Stopping infinite loop")

    # correct for durations that don't have a natural single note duration
    allowed_durations = sorted([float(x) for x in r2d.values()])
    cnt = 0
    while not {_nearest_frac(n["dur"]) for n in N}.issubset(allowed_durations):
        N1 = []
        for n in N:
            old_n = copy.deepcopy(n)
            if _nearest_frac(old_n["dur"]) not in allowed_durations:
                try:
                    largest_subdur = [x for x in allowed_durations if x < old_n["dur"] + _eps][-1]
                except IndexError as exc:
                    raise IndexError(f"{old_n["dur"] = }") from exc
                remainder = _nearest_frac(old_n["dur"] - largest_subdur)
                old_n["dur"] = _nearest_frac(largest_subdur)
                old_n["measure_pos_end"] = _nearest_frac(old_n["measure_pos_start"] + old_n["dur"])

                if abs(remainder) > 2*_eps:
                    if "ties" not in old_n:
                        old_n["ties"] = "start"
                    if old_n.get("ties") in {"stop", "continue"}:
                        old_n["ties"] = "continue"
                    new_n = copy.deepcopy(n)
                    new_n["global_pos"] = _nearest_frac(old_n["global_pos"] + old_n["dur"])
                    new_n["measure_pos_start"] = _nearest_frac(old_n["measure_pos_end"])
                    new_n["dur"] = _nearest_frac(remainder)
                    new_n["measure_pos_start"] += remainder
                    if n.get("ties") in {"start", "continue"}:
                        new_n["ties"] = "continue"
                    else:
                        new_n["ties"] = "stop"
                    N1.append(new_n)
            N1.append(old_n)
        N = N1

        cnt += 1
        if cnt > 5:
            raise ValueError("Can't resolve all durations.")


    M = {}
    for n in N:
        if n["measure"] not in M:
            M[n["measure"]] = []
        
        M[n["measure"]].append(n)

    for idx, m in M.items():
        M[idx] = sorted(m, key=lambda x: x["measure_pos_start"])

    measures = {}
    for k, v in M.items():
        for n in v:
            n["xmlnote"] = Note(n["note"], _float_to_dur(n["dur"]), ties=n.get("ties", None))
        
        # last_end = max(n["measure_pos_end"] for n in v)
        # remaining_rest = numerator - last_end
        # if remaining_rest > 0:
        #     v.append(
        #         {
        #             "xmlnote": Rest(remaining_rest),
        #             "measure": k,
        #             "measure_pos_start": last_end,
        #             "measure_pos_end": numerator
        #         }
        #     )
        measures[k] = v

    last_measure = max(measures.keys())
    for idx in range(last_measure):
        if idx not in measures:
            measures[idx] = [
                {
                    "xmlnote": Rest(numerator),
                    "measure": idx,
                    "measure_pos_start": 0.0,
                    "measure_pos_end": numerator
                }
            ]
    M = sorted(list(measures.values()), key=lambda x: x[0]["measure"])

    Ms = []
    for idx, m in enumerate(M):
        kwargs = {}
        notes = [n["xmlnote"] for n in m]
        if idx == 0:
            kwargs["time_signature"] = (numerator, denominator)
            kwargs["clef"] = ("G", 2, -1)
        if idx == len(M) - 1:
            kwargs["barline"] = "end"
            notes = pad_with_rests(notes, numerator)
        Ms.append(Measure(notes, **kwargs))

    return Ms

def create_musicxml(cells, title, filename=None, composer=DEFAULT_COMPOSER, part_name="Guitar", time_sig=(4, 4)):
    measures = big_ugly_func(time_sig, cells)

    score = Score(
        [
            Part(
                part_name=part_name,
                measures=measures
            )
        ],
        title=title,
        composer=composer
    )
    
    if filename:    
        score.export_to_file(filename)

    return score
