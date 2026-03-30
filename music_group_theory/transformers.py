import copy
from functools import partial

class Transformer:

    def __init__(self, _func):
        self._func = _func

    def transform(self, cell, repeats: int = 1, **kwargs):
        results = cell
        for i in range(repeats):
            results = self._func(results, **kwargs)
        return results
    
    def __call__(self, *args, **kwargs):
        return self.transform(*args, **kwargs)


def permute(cell, cycles):
    def apply_cycle(cell, cycle):
        cycle = [idx % len(cell) for idx in cycle]
        result = copy.copy(cell)
        for i, old_idx in enumerate(cycle):
            j = (i + 1) % len(cycle)
            new_idx = cycle[j] 
            result[new_idx] = cell[old_idx]
        return result

    result = cell

    if len(cycles) == 0:
        return result
    if not isinstance(cycles[0], list):
        cycles = [cycles]
    
    for cycle in reversed(cycles):
        result = apply_cycle(result, cycle)
    return result

def permutation_transformer(cycles):
    return Transformer(_func=partial(permute, cycles=cycles))

def shift(cell, parent_scale, shift_by: int = 1):
    # FIXME : protections if cell[j] not in parent 
    # FIXME : protections if i + shift_by out of index
    cell_idxs = [parent_scale.index(x) for x in cell]
    return [parent_scale[i + shift_by] for i in cell_idxs]

def shift_transformer(parent_scale):
    return Transformer(_func=partial(shift, parent_scale=parent_scale))


def complex_transformer(melodic_perm, rhythmic_perm, parent_scale):
    # parent_scale = [f"{note}{register}" for register in [4, 5, 6, 7, 8] for note in ["c", "d", "e", "f", "g", "a", "b"]]
    # melodic_cell = ["c4", "e4", "g4"]
    # rhythmic_cell = ["Q", "E", "E"]

    # melodic_perm = [[1, 2, 0]]
    # rhythmic_perm = [[1, 0]]

    rhythm_transformer = permutation_transformer(rhythmic_perm)

    melodic_permuter = permutation_transformer(melodic_perm)
    transpose_transformer = shift_transformer(parent_scale=parent_scale)

    melodic_transformer = Transformer(
        _func= lambda x, shift_by=1: melodic_permuter(transpose_transformer(x, shift_by=shift_by))
    )

    transformer = Transformer(
        _func=lambda x, shift_by=1: {
            "melody": melodic_transformer(x["melody"], shift_by=shift_by),
            "rhythm": rhythm_transformer(x["rhythm"])
        }
    )
    return transformer