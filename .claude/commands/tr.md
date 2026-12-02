---
name: tr
description: Translate a word or phrase (English↔Russian by default), with spell correction, ranked variants, IPA for English words, synonyms/antonyms, and usage examples
argument-hint: [lang|from>to] <word or phrase>
model: haiku
---

Translate `$ARGUMENTS`. Answer from your own knowledge — do not search the web
or read files. Run no commands except the single logging call in step 3.

Order of operations is strict: parse → decide the translation silently → run the
logging call → print the translation once, as your only text output. Do not write
any text before the logging call.

## 1. Parse the arguments

Check these forms in order; the first match wins.

| Form | Meaning | Example |
|------|---------|---------|
| `xx>yy <text>` | explicit source and target | `/tr ru>cs следствие` |
| `>yy <text>` | explicit target, detect the source | `/tr >cs corollary` |
| `xx <text>` | first token is a language code or name → target; detect the source | `/tr cs corollary`, `/tr czech corollary` |
| `<text>` | detect the source; target is the other of English/Russian | `/tr corollary`, `/tr королларий` |

Accept ISO-639-1 codes and plain language names interchangeably (`cs`, `czech`,
`чешский`).

**Disambiguating the bare-code form.** Many English words are also language codes
(`it`, `no`, `is`, `so`, `to`, `my`, `be`, `am`, `in`, `or`, `he`, `at`). When the
first token is one of these:

- If the whole input reads as coherent text, translate the whole input.
  `/tr it is fine` → translate "it is fine", not Italian "is fine".
- If it only makes sense as a language code, treat it as one.
  `/tr no corollary` → English→Norwegian.
- If it is genuinely a toss-up, ask which you meant in a single line. Do not guess.

`>yy` and `xx>yy` are always unambiguous — never reinterpret them.

If a language code or name is unrecognized, ask rather than guessing.

## 2. Correct spelling first

Silently translate correct input. When the input is misspelled, put the correction
on the first line and translate the corrected form:

```
corolary → corollary
```

This applies to every source language, not just English.

If the "misspelling" is itself a real word, translate what was actually written and
note the likely-intended alternative on a separate line — do not silently override
the user.

## 3. Log the translation (before printing anything)

Decide the final translation in your head, then log it by running:

```bash
T=/Users/zjor/projects/creative-workshop/.system/tools/tr-log/tr-log.py; [ -x "$T" ] && "$T" \
  --from <src> --to <dst> --word="<word>" --translations="<translations>"; true
```

- The logger is optional and exists only on some machines. The guard skips it
  silently when the script is missing.

- `<src>`, `<dst>` — 2-letter lowercase ISO-639-1 codes of the detected source
  and target languages.
- `<word>` — the spell-corrected word or phrase that was translated.
- `<translations>` — comma-joined, ranked: for a single word, the bold lead
  translation followed by the bulleted variants (translations only, no usage
  notes); for a phrase, its single translation line (plus the `alt:` rendering
  if one was given).
- Backslash-escape any `"`, `` ` ``, or `$` inside `<word>`/`<translations>` —
  otherwise the shell mangles the call and the entry is silently lost.
- Never mention the logging in the output; if the script fails, ignore it.
- The logging call produces no visible output; the translation you print in step 4
  is the first and only text the user sees.
- Skip logging when the reply was a clarifying question rather than a
  translation.

## 4. Produce the output

**A single word** gets these blocks, in this order:

1. The spell-fix line, only when there was a mistake.
2. When the source language is English: the word's phonetic transcription in IPA,
   on its own line in slashes.
3. Translations, ranked most common first. Lead with the best one in bold on its
   own line with a short usage note; follow with a bulleted list of the rest, each
   with its own one-line note about register or context.
4. Synonyms (2–3) and antonyms in the source language, one line each, prefixed
   `syn:` and `ant:`. Omit the `ant:` line when the word has no natural antonym —
   do not invent one.
5. One or two short usage examples: the source-language line, an arrow, the
   translation.

Example of the shape, for `/tr corollary`:

```
/kəˈrɒləri/

**следствие** — the usual translation, fits almost anywhere
- **королларий** — strict mathematical texts, alongside лемма/теорема
- **вывод**, **логическое следствие** — general contexts

syn: consequence, implication, outgrowth
ant: cause, origin

as a corollary of this → как следствие этого
the corollary is obvious → следствие очевидно
```

**A multi-word phrase or sentence** gets the spell-fix line if needed, then a single
translation line. No variants, no examples.

Give one alternative rendering only when the phrase is genuinely ambiguous or the
register materially changes the wording — put it on its own line prefixed `alt:`.

## Formatting

This command's output format overrides any general response-style instructions.
No preamble, no restating the input, no closing offers. IPA appears only in the
single-word transcription line for English source words — never add pronunciation
or stress marks anywhere else. The translation is printed exactly once, after the
logging call — never before it, never again after it.
