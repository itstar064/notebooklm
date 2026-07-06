# NotebookLM Automation Tool - Software Requirements Specification

## 1. Project Goal

Develop a Windows desktop automation tool in Python that automates repetitive interactions with Google NotebookLM for generating study materials.

The tool should automatically:

* Read PDF files page by page.
* Extract text from each page.
* Send the text to NotebookLM together with a predefined prompt.
* Wait until NotebookLM finishes generating its response.
* Copy the generated response.
* Save all responses into a Microsoft Word document.
* Continue until every page of the PDF has been processed.
* Repeat the same workflow for multiple PDFs.

The application should minimize manual work while remaining easy to operate.

---

# 2. Development Stack

Language

* Python 3.12+

Browser Automation

* Playwright (preferred)

GUI

* PySide6

Word Export

* python-docx

PDF Processing

* PyMuPDF (fitz)

Configuration

* JSON

Logging

* Python logging

---

# 3. Folder Structure

project/

```
app.py

config/

    config.json

pdf/

    sample1.pdf

    sample2.pdf

prompts/

    sample1.txt

    sample2.txt

output/

logs/

browser/

src/

    automation.py

    notebooklm.py

    pdf_reader.py

    word_writer.py

    prompt_manager.py

    gui.py

    settings.py
```

---

# 4. Workflow

Application starts

↓

Select PDF folder

↓

Select Prompt folder

↓

Launch Browser

↓

Login to Google

↓

Open NotebookLM

↓

For each PDF

```
Create new Word document

Load prompt assigned to this PDF

For every page

    Extract page text

    Combine:

        Prompt

        +

        Page Text

    Paste into NotebookLM

    Click Send

    Wait until response generation finishes

    Copy generated response

    Append response to Word

Save Word document
```

↓

Next PDF

↓

Finish

---

# 5. Functional Requirements

## PDF Reader

Must

* Read every page sequentially.
* Preserve text order.
* Support Japanese.
* Skip blank pages.

---

## Prompt Manager

Each PDF has its own prompt.

Example

pdf/

```
CivilCode.pdf
```

prompts/

```
CivilCode.txt
```

The prompt file is loaded automatically.

---

## NotebookLM Automation

Functions

* Launch Chrome or Edge
* Login with Google
* Restore previous session if available
* Open NotebookLM
* Open target notebook
* Locate chat textbox
* Paste prompt
* Paste page text
* Send message
* Wait until generation finishes
* Copy response

---

## Response Detection

The tool must detect when NotebookLM has completely finished generating.

Do NOT use a fixed timer.

Instead detect:

* Stop button disappears
* Generation animation stops
* Copy button appears
* DOM becomes stable

---

## Word Export

Create one Word document per PDF.

Example

CivilCode.pdf

↓

CivilCode.docx

Inside

Page 1

Question

NotebookLM Response

---

Page 2

Question

NotebookLM Response

---

Continue until the end.

---

# 6. Multiple Prompt Mode

Some prompts require multiple requests per page.

Example

Prompt A

↓

Response A

↓

Prompt B

↓

Response B

↓

Prompt C

↓

Response C

↓

Merge into same Word page section.

This number should be configurable.

config.json

{
"prompts_per_page": 3
}

---

# 7. Configuration

config.json

Store

Browser

Headless mode

Timeout

Notebook URL

Google profile path

Output folder

Retry count

Delay

---

# 8. GUI

Main Window

Buttons

* Select PDF Folder
* Select Prompt Folder
* Start
* Stop
* Pause

Progress

Current PDF

Current Page

Current Prompt

Elapsed Time

Remaining

Log Viewer

---

# 9. Error Handling

Retry when

NotebookLM timeout

Network error

Browser crash

Clipboard failure

Word save failure

Retry count configurable.

---

# 10. Logging

Save

logs/

20260706.log

Include

Time

Current PDF

Current Page

Prompt

Success

Failure

Retry

---

# 11. Future Features

Support OCR PDFs.

Support DOCX input.

Support TXT input.

Support Markdown input.

Support multiple NotebookLM notebooks.

Support parallel browser execution.

Support export to TXT.

Support export to Markdown.

Support resume after interruption.

---

# 12. Required Files from Client

Before development begins, the client should provide:

1. Sample PDF files (1–2 files)
2. Prompt file(s) for each PDF
3. NotebookLM notebook URL
4. Google account (or logged-in browser profile)
5. Sample output Word document (optional but recommended)

---

# 13. Deliverables

* Python source code
* requirements.txt
* Executable (.exe) if requested
* Configuration files
* User manual
* Operation video
* Sample project

---

# 14. Success Criteria

The application should automatically:

* Read every page from each PDF.
* Send the correct prompt and page text to NotebookLM.
* Wait for NotebookLM to finish.
* Capture the generated response.
* Save responses into one Word document per PDF.
* Repeat until all PDFs are processed without manual copy-and-paste.
