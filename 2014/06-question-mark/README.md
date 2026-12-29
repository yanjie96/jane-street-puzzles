# Question Mark

- **Month:** June 2014
- **Official puzzle:** https://www.janestreet.com/puzzles/question-mark-index/
- **Answer:** **fifty (50)**

## The puzzle, paraphrased

The puzzle page gives no instructions at all. It prints a list of nineteen
integers followed by a question mark:

> 223934, 1541, 14839, 259071087, 191558, 425859973, 276971, 137149,
> 27539479, 137149, 467797, 27539479, 137149, 467797, 745921,
> 277660180457, 989, 2078809, 18095
>
> ?

The task is to figure out what is being asked and answer it.

## Logical derivation

### Step 1: The numbers look like coded words

Several observations point toward "each number encodes one word of a
sentence, and the question mark asks us to answer the sentence":

- There are 19 numbers, a plausible word count for one sentence.
- Numbers repeat exactly where words in a sentence might repeat:
  `137149` appears three times (positions 8, 10, 13), and `27539479` and
  `467797` each appear twice, in the pattern
  `… A B A C B A C …` (positions 8–14). That pattern strongly suggests a
  spelled-out sequence of digits, something like "six seven six nine
  seven six nine", where the same digit word recurs.
- Every number is composite with only small prime factors. Factoring all
  nineteen (the code does this by trial division) shows that **every prime
  factor of every number is among the first 26 primes** (2 through 101).
  That is exactly the count needed for a 26-letter alphabet, and it cannot
  be a coincidence across numbers as large as 277,660,180,457.

### Step 2: Guess the code — nth prime ↔ nth letter

The natural code matching Step 1 is:

- `a` ↔ 1st prime = 2, `b` ↔ 2nd prime = 3, `c` ↔ 3rd prime = 5, …,
  `z` ↔ 26th prime = 101.
- A word is encoded by multiplying the primes of its letters.

Because multiplication is commutative, the encoding forgets letter order:
decoding recovers only the *multiset* of letters, which must then be
anagrammed into a word. That also explains why the puzzle is titled
"Question Mark" and gives no further structure — the anagramming is part
of the intended work, and the sentence context disambiguates it.

### Step 3: Decode each number

Factoring each number, mapping each prime factor to its letter, and
anagramming gives:

| # | Number | Prime factors | Letters | Word |
|---|--------|---------------|---------|------|
| 1 | 223934 | 2 · 19 · 71 · 83 | a h t w | **what** |
| 2 | 1541 | 23 · 67 | i s | **is** |
| 3 | 14839 | 11 · 19 · 71 | e h t | **the** |
| 4 | 259071087 | 3 · 11 · 41 · 43 · 61 · 73 | b e m n r u | **number** |
| 5 | 191558 | 2 · 19 · 71 · 71 | a h t t | **that** |
| 6 | 425859973 | 7 · 11 · 23 · 37 · 67 · 97 | d e i l s y | **yields** |
| 7 | 276971 | 47 · 71 · 83 | o t w | **two** |
| 8 | 137149 | 23 · 67 · 89 | i s x | **six** |
| 9 | 27539479 | 11 · 11 · 43 · 67 · 79 | e e n s v | **seven** |
| 10 | 137149 | 23 · 67 · 89 | i s x | **six** |
| 11 | 467797 | 11 · 23 · 43 · 43 | e i n n | **nine** |
| 12 | 27539479 | 11 · 11 · 43 · 67 · 79 | e e n s v | **seven** |
| 13 | 137149 | 23 · 67 · 89 | i s x | **six** |
| 14 | 467797 | 11 · 23 · 43 · 43 | e i n n | **nine** |
| 15 | 745921 | 11 · 19 · 43 · 83 | e h n w | **when** |
| 16 | 277660180457 | 11 · 23 · 43 · 61 · 71 · 71 · 83 | e i n r t t w | **written** |
| 17 | 989 | 23 · 43 | i n | **in** |
| 18 | 2078809 | 19 · 23 · 67 · 71 | h i s t | **this** |
| 19 | 18095 | 5 · 7 · 11 · 47 | c d e o | **code** |

The repeated-number pattern from Step 1 lands exactly on the digit words,
which confirms the guess: the sentence reads

> **What is the number that yields two six seven six nine seven six nine
> when written in this code?**

Each anagram is forced by the sentence context (e.g. `ahtt` could only be
"that" after "the number", `einn` is "nine" among the other digit words),
and re-encoding each chosen word reproduces the given number exactly —
the code asserts this for all nineteen words.

### Step 4: Answer the decoded question

The digit words spell the target **26769769**. We need the number which,
written in this code, yields 26769769 — i.e. a number whose English name,
encoded letter by letter, equals 26769769.

Apply the decoding half of the code to the target itself:

- 26769769 = 13² · 23 · 71 · 97.
- 13 is the 6th prime → `f`; 23 is the 9th prime → `i`; 71 is the 20th
  prime → `t`; 97 is the 25th prime → `y`.
- The letters are therefore **f, f, i, t, y**, which anagram to
  **"fifty"**.

So the number is **fifty**, i.e. **50**. Direct check:
`f·i·f·t·y` = 13 · 23 · 13 · 71 · 97 = 26,769,769. ✓

### Step 5: Why this is the unique answer

- The target is a *single* coded number, so the answer's English name must
  be a *single word*: a multi-word name such as "one hundred fifteen"
  would be written in the code as several numbers, one per word.
- Any single-word name coding to 26769769 must have exactly the letters
  {f, f, i, t, y} (unique factorisation), so it must be an anagram of
  those letters that is also a number name.
- The one-word English number names are 0–19, the round tens
  (twenty, thirty, …, ninety), and the scale words (hundred, thousand,
  million, …). The code enumerates all of these and confirms that
  **"fifty" is the only one** whose encoding equals 26769769. (This is a
  check over the English number-name vocabulary, which is the natural
  scope for a wordplay puzzle; within that scope the answer is unique.)

## How the code maps to the derivation

`solution.py` (Python 3, standard library only) implements each step:

- `first_primes(26)` builds the letter↔prime table (Step 2).
- `prime_factors` factorises by trial division; `letters_of_number`
  converts a number's prime factors back to letters and raises if any
  factor lies outside the first 26 primes — the Step 1 observation,
  checked for every given number.
- `decode_number` anagram-matches the recovered letters against a small
  lexicon of common English words (including decoys such as other
  question words and digit words) and requires exactly one match;
  `decode_puzzle` decodes all nineteen numbers (Step 3).
- `target_from_question` reads the digit words out of the decoded
  question to form 26769769, and `find_number_yielding` searches the
  one-word number names from `one_word_number_names` for the unique name
  encoding to that target (Steps 4–5).
- `solve()` runs the whole chain and asserts that re-encoding every
  decoded word reproduces the puzzle's numbers and that the answer's name
  re-encodes to the target.

## Running

```sh
python3 solution.py
# Decoded question: what is the number that yields two six seven six nine seven six nine when written in this code?
# Target number spelled in the question: 26769769
# Answer: fifty (50)

python3 -m unittest test_solution -v
```

## Verification note

The derivation above was worked out from the puzzle statement; the final
answer was then cross-checked against Jane Street's official solution
page (https://www.janestreet.com/puzzles/question-mark-solution/), which
confirms "fifty" (with "50" also accepted). The unit tests additionally
verify the factorisations, the exact decoded question, the target number,
the encoding 13 · 23 · 13 · 71 · 97 = 26769769, and uniqueness of
"fifty" among one-word number names.
