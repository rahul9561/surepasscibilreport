# CIBIL Advanced Report: JSON to PDF

Turns a CIBIL Advanced Report JSON response into a PDF laid out like `sample/sample28.pdf`.

```bash
pip install -r requirements.txt
python -m cibil_pdf_generator input/response.json -o output/cibil_report.pdf
```

Several customers at once (`-o` is then a folder):

```bash
python -m cibil_pdf_generator a.json b.json -o output/
```

The exit code is 0 on success and 1 if any file failed. `--static-dir` (or the
`CIBIL_PDF_STATIC_DIR` environment variable) points at another `static/` folder; `-v` shows progress.

## Use it in another project

Build the package once, then install the wheel in the other project's environment:

```bash
python -m pip wheel . --no-deps -w dist
pip install dist/surecibil_pdf_generator-1.0.0-py3-none-any.whl
```

While still changing the engine, `pip install -e D:/path/to/this/folder` picks up edits immediately.
Fonts, logo and CSS are inside the wheel; Pango (see below) must be installed on the machine.

```python
from cibil_pdf_generator import ReportDataError, generate_pdf, render_pdf

generate_pdf("response.json", "report.pdf")   # from a file
generate_pdf(api_response, "report.pdf")      # from a dict
pdf_bytes = render_pdf(api_response)          # in memory, e.g. for a web response
```

A web endpoint, here in FastAPI (a plain `def`, since rendering takes seconds of CPU):

```python
@app.post("/cibil-report")
def cibil_report(payload: dict):
    try:
        pdf = render_pdf(payload)
    except ReportDataError as exc:
        raise HTTPException(422, str(exc))
    return Response(pdf, media_type="application/pdf")
```

`ReportDataError` means the JSON is not a usable report. The install also adds a `cibil-pdf` command
taking the same arguments as `python -m cibil_pdf_generator`. For a new release, raise `__version__`
in `cibil_pdf_generator/__init__.py` and rebuild.

## Why WeasyPrint

The reference PDF was itself produced by WeasyPrint 69.0, and `static/css/report.css` is written for
it. Using the same engine gives the same text metrics and page breaks, which ReportLab could only
approximate. The version is pinned because page breaks can change between releases.

WeasyPrint needs the Pango library. On Windows install the GTK3 runtime or MSYS2 Pango; on
Debian/Ubuntu run `apt install libpango-1.0-0 libpangoft2-1.0-0`. `GLib-GIO-WARNING ... UWP app`
lines on Windows come from GTK and are harmless.

## Structure

| Path | Role |
|---|---|
| `generator.py`, `cli.py` | JSON -> view model -> HTML -> PDF; command line |
| `config.py`, `styles.py` | Paths and wording; fonts, page box, running header/footer |
| `codes.py` | Bureau code -> label tables |
| `sections/*.py` | One module per section: JSON to formatted values |
| `templates/sections/*.html` | One template per section |
| `utils/` | Formatting; envelope checks and unmapped-field warnings |

Page breaks, continuation pages and repeated table headers are handled by CSS.

## Data rules

- `null`, blank, `NA` and `-1` print as `-`. A score of `-1` prints as `NH`.
- An account is closed when `dateClosed` holds a date, otherwise it is open.
- The payment grid uses `monthlyPayStatus`, falling back to the `paymentHistory` string.
- Totals are printed as the bureau sent them, never recomputed.
- Codes missing from `codes.py` print as received. **Check `codes.py` against your CIBIL
  specification**: the official document was not available when the tables were written.
- A bureau field the report does not know is logged as a warning, by name only.
- Not printed, because they describe the API call and not the credit record: `report_id`, `client_id`,
  `amount`, `status`, `report_type`, and the request's own `mobile`, `pan` and `full_name`.

## Differences from the reference

- Added, because the JSON has the data: Score Details, Account Summary, enquiry totals and
  Type of Collateral.
- Security Status prints only if the JSON has `securityStatus`; it is not guessed from the loan type.
- The reference has no enquiries, so the enquiry list follows the style of its other cards.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

Reports contain personal data: keep `input/`, `output/` and `sample/` out of version control.
