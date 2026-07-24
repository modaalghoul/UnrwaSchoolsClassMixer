# ClassMixer

## English Description
ClassMixer is a desktop application for mixing student classes into exam halls, with Arabic support and export capabilities. It reads class data from Excel files, mixes two selected classes into four output groups, and exports the results to Excel and PDF formats.

### Features
- Load class data from Excel files.
- Select two classes and mix them into four groups.
- Export results as Excel workbook.
- Export results as PDF with optional extra columns.
- Arabic user interface with right-to-left layout.

## وصف المشروع باللغة العربية
ClassMixer هو تطبيق سطح مكتب لخلط الشعب الدراسية وتوزيعها على قاعات الامتحان. يقرأ بيانات الطلاب من ملفات Excel، ويخلط شعبتين محددتين إلى أربعة مجموعات، ثم يسمح بتصدير النتائج إلى Excel و PDF.

### الميزات
- تحميل بيانات الشعب من ملف Excel.
- اختيار شعبتين وخلطهما إلى أربعة مجموعات.
- تصدير النتائج إلى ملف Excel.
- تصدير النتائج إلى ملف PDF مع إمكانية إضافة أعمدة إضافية.
- واجهة مستخدم عربية مع اتجاه من اليمين إلى اليسار.

## Requirements
- Python 3.10+ (or compatible)
- PyQt6
- pandas
- openpyxl
- reportlab
- arabic-reshaper
- python-bidi
- xlrd

## Installation
1. Create a virtual environment:
   ```bash
   python -m venv venv
   ```
2. Activate the virtual environment:
   - Windows PowerShell:
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - Windows Command Prompt:
     ```cmd
     .\venv\Scripts\activate.bat
     ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage
Run the application with:
```bash
python main.py
```

## Notes
- Ensure the Excel file structure matches the application expectations.
- For PDF export, the required packages are `reportlab`, `arabic-reshaper`, and `python-bidi`.
