# Ifti PDF Viewer

<p align="center">
  <img src="app_icon.png" alt="Ifti PDF Viewer icon" width="96">
</p>

**Ifti PDF Viewer v4.0** is a fast, friendly PDF viewer and editor for Windows, built with Python, PyQt6, and PyMuPDF. It comes with a one-click automatic installer — no manual setup, no prompts.

## Download & Install (Windows 10/11)

1. Download **`IftiPDFViewer-v4.zip`** from the [latest release](https://github.com/Mdadnanchowdhuryifti/IftiPDFViewer/releases/latest).
2. Unzip it anywhere on your computer.
3. Double-click **`INSTALL_IFTI_PDF_VIEWER.bat`**.

The installer then automatically:

- Installs Python 3.12 silently if you don't have it yet
- Installs the required PDF libraries (PyQt6 + PyMuPDF)
- Builds the standalone `IftiPDFViewer.exe` with the red PDF icon
- Installs to your standard Windows folder (`%LOCALAPPDATA%\IftiPDFViewer`)
- Registers Ifti PDF Viewer in Windows Installed Apps (with an uninstaller)
- Creates Desktop & Start Menu shortcuts
- Registers the `.pdf` file association and red PDF icon
- Opens Ifti PDF Viewer when finished

### Make every PDF open in Ifti PDF Viewer

Windows 10/11 protects your default PDF choice, so if PDFs still open in Edge/Chrome after installing:

- Inside Ifti PDF Viewer, click **Tools → Set as Default PDF App (Windows)...**, or
- Right-click any `.pdf` → **Open with** → **Choose another app** → select **Ifti PDF Viewer** → click **Always**.

After that, every PDF on your PC shows the red PDF icon and opens directly in Ifti PDF Viewer.

## Features

- **Tabbed viewing** — open multiple PDFs, with an Open Recent menu
- **Reading comfort** — zoom, Fit Width / Fit Page, fullscreen, sidebar, and Normal / Sepia (eye-care) / Night Mode reading themes
- **Search & copy** — find text in the document and copy selected text
- **Annotations** — highlight, underline, and strikeout selected text
- **Page editing** — rotate pages, insert pages from another PDF, insert blank pages, delete pages
- **Merge & split** — merge multiple PDFs, or split / extract pages into a new PDF
- **Export** — save the current page or all pages as PNG images
- **Password protection** — protect a PDF with AES-256 encryption, and open encrypted PDFs
- **Printing & properties** — print directly and view document properties

## Run from Source

Requirements: Python 3.12+ on Windows.

```powershell
pip install -r requirements.txt
python ifti_pdf_viewer.py
```

Dependencies are listed in [`requirements.txt`](requirements.txt) (PyQt6 and PyMuPDF).

## Uninstall

Uninstall cleanly anytime from:

- Windows **Settings → Apps → Installed apps → Ifti PDF Viewer → Uninstall**, or
- Start Menu → **Ifti PDF Viewer → Uninstall Ifti PDF Viewer**

## Project Files

| File | Purpose |
| --- | --- |
| `ifti_pdf_viewer.py` | The Ifti PDF Viewer application |
| `INSTALL_IFTI_PDF_VIEWER.bat` | One-click installer entry point |
| `installer.ps1` | Automatic installer script |
| `IftiPDFViewer_Setup.iss` | Inno Setup installer definition |
| `Uninstall.bat` / `Uninstall_IftiPDFViewer.ps1` | Uninstaller |
| `requirements.txt` | Python dependencies |
| `app_icon.ico` / `app_icon.png` | Application icon |
| `README.txt` | Plain-text install guide included in the download |
