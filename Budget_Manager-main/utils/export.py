import io
import os
from datetime import datetime

import pandas as pd
from fpdf import FPDF

from utils.currency import fmt


def _sanitize_pdf_text(text) -> str:
    """
    Normalize text for PDF output:
    - Keep Unicode (we use a Unicode TTF font when available)
    - Strip control characters that can confuse layout engines
    """
    if text is None:
        return ""
    s = str(text)
    # Remove ASCII control chars except tab/newline (we don't pass newlines to multi_cell anyway)
    s = "".join(ch for ch in s if ch in ("\t", "\n") or ord(ch) >= 32)
    # Replace non-breaking spaces with regular spaces for predictable wrapping
    s = s.replace("\u00A0", " ")
    return s


def _wrap_pdf_text(text: str, *, max_token_chars: int = 48) -> str:
    """
    FPDF can fail to wrap extremely long "words" (no spaces), e.g. URLs/IDs.
    Insert spaces so line breaking always has valid breakpoints.
    """
    if not text:
        return ""
    parts = str(text).split(" ")
    out = []
    for p in parts:
        if len(p) <= max_token_chars:
            out.append(p)
            continue
        # chunk long tokens so FPDF can break them
        chunks = [p[i : i + max_token_chars] for i in range(0, len(p), max_token_chars)]
        out.append(" ".join(chunks))
    return " ".join(out)


def _find_unicode_font_path() -> str | None:
    """
    Try to locate a Unicode-capable TTF font for fpdf2.
    Prefers DejaVuSans (great Unicode coverage). Falls back to common Windows fonts.
    """
    candidates = [
        # Project-local (if user adds fonts later)
        os.path.join(os.getcwd(), "assets", "fonts", "DejaVuSans.ttf"),
        os.path.join(os.getcwd(), "fonts", "DejaVuSans.ttf"),
        # Windows fonts (Segoe UI includes ₹ on modern Windows)
        r"C:\Windows\Fonts\DejaVuSans.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in candidates:
        try:
            if p and os.path.exists(p):
                return p
        except Exception:
            continue
    return None


def _effective_page_width(pdf: FPDF) -> float:
    """
    Compute a safe, non-zero usable width for text containers.
    Never returns <= 0.
    """
    # fpdf2 provides `epw` (effective page width). Prefer it when available.
    epw = getattr(pdf, "epw", None)
    if isinstance(epw, (int, float)) and epw > 0:
        return float(epw)
    w = float(getattr(pdf, "w", 0) or 0)
    l = float(getattr(pdf, "l_margin", 0) or 0)
    r = float(getattr(pdf, "r_margin", 0) or 0)
    usable = w - l - r
    # Conservative fallback for A4-ish layout (in mm) if something is wrong.
    if usable <= 1:
        return 180.0
    return float(usable)


def _safe_multicell(pdf: FPDF, h: float, text: str, *, w: float | None = None):
    """
    Wrapper around `multi_cell` that ensures width is valid and cursor isn't beyond margins.
    Prevents: "Not enough horizontal space to render a single character"
    """
    # Reset x to left margin if current cursor leaves too little space.
    # Even a small positive width (e.g. 1-2mm) can still trigger the exception
    # depending on font size & glyph width, so enforce a practical minimum.
    min_w = 30.0  # mm; comfortably fits any single glyph at our font sizes
    try:
        # Remaining width at current cursor position:
        remaining = float(pdf.w) - float(pdf.r_margin) - float(pdf.get_x())
        if remaining < min_w:
            pdf.set_x(pdf.l_margin)
    except Exception:
        try:
            pdf.set_x(pdf.l_margin)
        except Exception:
            pass

    usable_w = float(w) if isinstance(w, (int, float)) and w else _effective_page_width(pdf)
    if usable_w < min_w:
        usable_w = max(min_w, _effective_page_width(pdf))
    safe_text = _wrap_pdf_text(_sanitize_pdf_text(text))
    return pdf.multi_cell(usable_w, h, safe_text)


def export_csv(df, filename="export.csv"):
    return df.to_csv(index=False).encode("utf-8"), filename


def export_excel(dfs: dict, filename="report.xlsx"):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for sheet, df in dfs.items():
            safe_name = sheet[:31]
            df.to_excel(writer, sheet_name=safe_name, index=False)
    buffer.seek(0)
    return buffer.getvalue(), filename


def generate_pdf_report(user, summary: dict, transactions_df, filename="report.pdf"):
    try:
        pdf = FPDF()
        pdf.set_margins(15, 15, 15)
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        # Use a Unicode-capable font so ₹ and other characters render correctly.
        font_path = _find_unicode_font_path()
        if font_path:
            pdf.add_font("SBUnicode", "", font_path, uni=True)
            pdf.add_font("SBUnicode", "B", font_path, uni=True)
            base_font = "SBUnicode"
        else:
            # Last resort: core font (may not render ₹). Still keep app stable.
            base_font = "Helvetica"

        usable_w = _effective_page_width(pdf)

        pdf.set_font(base_font, "B", 18)
        pdf.set_x(pdf.l_margin)
        pdf.cell(usable_w, 12, "SmartBudget AI - Financial Report", ln=True)

        pdf.set_font(base_font, "", 11)
        pdf.set_x(pdf.l_margin)
        pdf.cell(usable_w, 8, _sanitize_pdf_text(f"User: {user.get('full_name') or user['username']}"), ln=True)
        pdf.set_x(pdf.l_margin)
        pdf.cell(usable_w, 8, _sanitize_pdf_text(f"Generated: {datetime.now().strftime('%d %b %Y %H:%M')}"), ln=True)
        pdf.ln(6)

        pdf.set_font(base_font, "B", 13)
        pdf.set_x(pdf.l_margin)
        pdf.cell(usable_w, 10, "Summary", ln=True)
        pdf.set_font(base_font, "", 11)
        currency = user.get("currency", "INR")
        for key, val in summary.items():
            if isinstance(val, (int, float)):
                val = fmt(val, currency)
            pdf.set_x(pdf.l_margin)
            pdf.cell(usable_w, 7, _sanitize_pdf_text(f"{key}: {val}"), ln=True)

        if not transactions_df.empty:
            pdf.ln(4)
            pdf.set_font(base_font, "B", 13)
            pdf.set_x(pdf.l_margin)
            pdf.cell(usable_w, 10, "Recent Transactions", ln=True)
            pdf.set_font(base_font, "", 9)
            for _, row in transactions_df.head(30).iterrows():
                line = " | ".join(str(v) for v in row.values)
                _safe_multicell(pdf, 6, line, w=usable_w)

        # fpdf2: output(dest="S") gives a str; encode to bytes for Streamlit download
        out = pdf.output(dest="S")
        if isinstance(out, (bytes, bytearray)):
            data = bytes(out)
        else:
            data = str(out).encode("latin-1", errors="replace")
        return data, filename
    except Exception as e:
        # Don't crash the whole app. Let the UI show a friendly error.
        return None, f"FAILED_{filename}"
