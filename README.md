# One Line: The Funniest Excuse for Being Late to Work

## The line

> Sorry I'm late, my alarm clock quit this morning and left a resignation note on my pillow.

The line is exactly 90 characters long: one sentence, one line, no
more and no less.

## How to run it

```bash
python3 main.py
```

The program prints the line to stdout and writes it (plus a trailing
newline) to the harness output path: a positional argument, or
`--output`, or the `MAKEFUN_OUTPUT_DIR` environment variable, or the
default `/output/entry.txt`.

Run the tests with:

```bash
python3 -m unittest test_entry
```

## Design rationale

The joke treats the alarm clock like an employee: it did not just fail
to ring, it *quit* — and it left a resignation note on the pillow, the
one place its boss is guaranteed to find it. That is ridiculous enough
to be funny, yet believable enough to say to a manager with a straight
face: the blame lands on a household object, not on the person, and
the image of a tiny resignation note is instantly clear. One sentence
keeps it easy to deliver in a single breath, which is exactly what a
late arrival needs.
