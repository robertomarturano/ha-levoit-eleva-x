# Contributing to Levoit Eleva X

Thanks for your interest: contributions of any size are welcome.

## Tell us about your purifier

Only two models have been tried on a real purifier. The most useful contribution is a report on another one:

1. Look at the [table of models](docs/guides/compatibility.md#models-and-functions): it lists the exact code of each model.
2. Say which functions work and which do not: that is how a model becomes verified.
3. If your model is missing, or the app has a function that Home Assistant does not show, see [Support, discovery and function mapping](docs/guides/support.md).
4. Open an issue with the form **New model or tried functions** or **Function mapping result**.

## Report a bug

Read [Problems](docs/guides/problems.md) and the [known bugs](docs/releases/known-bugs.md) first, then use the **Bug report** form. Read every file before you attach it: the page is public.

## Report a security problem

Not in a public issue: see the [security policy](SECURITY.md).

## Correct a translation

German, Spanish, French, Dutch and Portuguese have not been read by a native speaker yet. Open an issue with the present text and the one you propose.

## Pull requests

- Open an issue first for anything bigger than a small correction. One subject for each pull request.
- Say which exact models it touches and how you tested it, and on which purifier. The complete tests are not in this repository: the maintainer runs them.
- Before you open it: `pip install ruff`, then `ruff check custom_components`.
- A new text goes in `strings.json` and in every file of `translations`.
- Supported versions of pyvesync are limited on purpose: do not change the requirement.
- Never include passwords, tokens, account data or device identifiers. Name the source and the licence of code that is not yours.
- **Rights.** You keep the copyright of what you write. By opening a pull request you confirm that you may contribute it, and you allow Roberto Marturano to distribute it with the project under its [licence](LICENSE), under a different licence later, and in commercial permissions given to others.

The [index](docs/README.md) lists every page. This is a hobby project, kept in spare time: no dates are promised.
