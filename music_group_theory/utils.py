NUM_OCTAVES = 9

_notes_to_order = {
    "c": 0,
    "c#": 1,
    "db": 1,
    "d": 2,
    "d#": 3,
    "eb": 3,
    "e": 4,
    "f": 5,
    "f#": 6,
    "gb": 6,
    "g": 7,
    "g#": 8,
    "ab": 8,
    "a": 9,
    "a#": 10,
    "bb": 10,
    "b": 11 
}

def _sort_scale_notes(scale_notes):
    temp = sorted([(n, _notes_to_order[n]) for n in scale_notes], key=lambda x: x[1])
    return [y[0] for y in temp]

def create_parent_scale(scale_notes):
    scale_notes = _sort_scale_notes(scale_notes)
    return [f"{note}{register}" for register in range(NUM_OCTAVES) for note in scale_notes]


NOTES_TO_ORDER = {}
for i in range(NUM_OCTAVES):
    for n, j in _notes_to_order.items():
        NOTES_TO_ORDER[f"{n}{i}"] = j + 12*i
NOTES_TO_ORDER

def highest_note(notes):
    return max([NOTES_TO_ORDER[x] for x in notes])

def lowest_note(notes):
    return min([NOTES_TO_ORDER[x] for x in notes])

def get_note_order(note):
    return NOTES_TO_ORDER[note]

def is_note_in_range(note, lower, upper):
    o = NOTES_TO_ORDER[note]
    if o > NOTES_TO_ORDER[upper]:
        return False
    if o < NOTES_TO_ORDER[lower]:
        return False
    return True