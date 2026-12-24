# Changelog

## 1.0.0

The Riskatlas redesign. The data, the model, KRI values, ranks, risk classes, page
addresses and the `?ar=` parameter are unchanged.

### Added

- **Riskatlas on Startsida:** a map of the municipalities by risk class, with a year
  slider, municipality search (Ctrl K) and a fact card. The card shows rank with
  uncertainty, the five contributions, the underlying values and, when one exists, a
  municipality with nearly the same debt in the opposite class.
- Archivo and Archivo Narrow, served by the app itself. No external font request.
- `tests/test_design_tokens.py`: contrast, colour vision and token use.
- A CI workflow that runs the tests and the Swedish copy check.

### Changed

- Risk classes are blue, sand and orange instead of green, amber and red, in the app and
  in the PDF report. The pair blue and orange also holds for colour-blind readers.
- White sheets on a slate ground replace the navy and gold look on every page.
- Contribution bars use a fixed scale, so municipalities can be compared by eye.
- On phones, tables are tighter, the map legend no longer collides with the zoom
  buttons, and the radar labels are no longer cut off.
- The PDF report has one page per chapter, five in all instead of ten, and the summary
  shows the most and least vulnerable municipalities side by side.

### Fixed

- PDF: the footer was drawn on the following page, which left the first page without one
  and added an empty page at the end. The cover date is in Swedish, and the uncertainty
  note points to the right section.
- The colour scale on the Riksöversikt map uses a decimal comma.
- The source table on Källor och metod shows every column without sideways scrolling on
  desktop.
