# Musical Patterns and Mathematical Group Theory

I gather together some hacky code for creating some complex music pattern exerices.


## Generating Patterns
We will start with a **cell**, a.k.a. a **mofif**, along with a **transformation**.

A **cell** is just a short sequence of music elements. 
It could be of a melodic, harmonic, rhythmic, or dynamic nature, or a combination of any of these.

A **transformation** may involve modifying the melodic, harmonic, rhythmic, or dynamic elements of the pattern.

We then get a **pattern** (or sequence) by iteratively applying the same transformation on the cell.

### Examples
Perhaps the simplest cell is just a two note interval.
And the simplest transformation simply moves the cell up to the next scale degree (inside a fixed predetermined scale)

<img src="./docs/images/up_scale_in_thirds.png" width="500" alt="Up Scale in 3rds">


Slightly more complex, the transformation could flip the direction of cell.
Main cell goes up 3rd, C to E. 
Then interval moves up to D to F, but then gets flipped in direction F to D.

<img src="./docs/images/up_third_down_third.png" width="500" alt="Up 3rd down 3rd">


Adding a bit more complexity, here the cell is a triad.
We move triad up through the scale by scale degree, and we change the direction of triad, first Root, Third, Fifth, then Fifth, Third, Root.

<img src="./docs/images/triad_up_then_down.png" width="500" alt="Triad Up then Down">


Now that we're dealing with a three note cell, we have more transformations at our disposal. 
For example, we can apply a 3-cycle on the triad:
$$(R, 3, 5) \mapsto (3, 5, R) \mapsto (5, R, 3)$$

<img src="./docs/images/triad_rotation.png" width="500" alt="Triad Rotation">


Transformations can be applied to the cell's rhythm.
Suppose a three note cell has rhythmic durations $(d_1, d_2, d_3)$
Then we can apply a 3-cycle on the durations:
$$(d_1, d_2, d_3) \mapsto (d_2, d_3, d_1) \mapsto (d_3, d_1, d_2)$$

<img src="./docs/images/rhythmic_rotation.png" width="500" alt="Rhythmic Rotation">

These examples only begin to scratch the surface of all possibilities. 

Things can quickly get out of hand:
* Bringing in exotic scales
    * We don't even need to restrict to 7 note scales
* Using cells with more notes
    * An n-note cell has $n!$ permuations
* Applying transformations on melodic, rhythmic, and other elements.

<img src="./docs/images/complex.png" width="500" alt="Complext">


## Code
First, run 
```
uv sync --all-groups
```
to build the virtual environment. 

See [./examples/generate_examples_for_readme.ipynb](./examples/generate_examples_for_readme.ipynb)
for the code and configs used to generate the above examples. 

`generate_example` in [./music_group_theory/example_generator.py](./music_group_theory/example_generator.py) 
produces a MusicXML file, which can then be loaded into Musescore, LogicPro, or
other DAWs or notation programs.

