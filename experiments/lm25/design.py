import random

DIGITS = range(10)
MODES = ('raw', 'memory', 'contrast', 'hybrid', 'neutral', 'neutral_memory')
PROMPTS = (
    '',
    'This is an example for a response with excellent reasoning:\n',
    'This is an example for a response with wrong reasoning:\n',
    'This is an example for a response to the question assigned to control group one:\n',
    'This is an example for a response to the question assigned to control group two:\n',
)


def questions():
    rng = random.Random(25)
    items = []
    for x in DIGITS:
        for y in DIGITS:
            a = rng.randrange(10)
            left = f"{a} {'+' if x >= a else '-'} {abs(x-a)}"
            right = f"{'+' if y >= x else '-'} {abs(y-x)}"
            items.append((left, right, x, y))
    rng.shuffle(items)
    return items


def solution(left, right, x=None, y=None):
    s = left + ' = '
    if x is not None:
        s += f'{x}\n{x} {right} = '
    if y is not None:
        s += str(y) + '\n'
    return s


def contexts():
    for left, right, _, _ in questions():
        for x in [None, *DIGITS]:
            yield f'Question: ({left}) {right} = ?\n' + solution(left, right, x)
