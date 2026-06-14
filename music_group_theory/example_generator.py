from .transformers import complex_transformer
from .musicxml import create_musicxml
from .utils import get_note_order, highest_note, lowest_note, create_parent_scale

def generate_example(
        scale_notes,
        melodic_perm,
        rhythmic_perm,
        cell,
        title,
        time_sig=None,
        note_range=None,
        max_iters=50,
        shift_by=1,
        output_dir="../outputs/"
    ):

    if note_range is None:
        note_range = ["a2", "c5"]
    for i in range(len(note_range)):
        if not isinstance(note_range[i], int):
            note_range[i] = get_note_order(note_range[i])

    if time_sig is None:
        time_sig = [3, 4]

    parent_scale = create_parent_scale(scale_notes)

    transformer = complex_transformer(parent_scale=parent_scale, melodic_perm=melodic_perm, rhythmic_perm=rhythmic_perm)
    cells = [cell]

    for idx in range(1, max_iters):
        candidate = transformer(cells[-1], shift_by=shift_by)

        # change direction from low to high
        if shift_by == 1 and highest_note(candidate["melody"]) > note_range[1]:
            shift_by = -1
            candidate = transformer(cells[-1], shift_by=shift_by)

        # back down to bottom, so stop
        if shift_by == -1 and lowest_note(candidate["melody"]) < note_range[0]:
            print("Stopped early, ", idx)
            break
        cells.append(candidate)

    filename = output_dir + title.lower().replace(" ", "_") + ".musicxml"
    create_musicxml(cells=cells, time_sig=time_sig, title=title, filename=filename)
