# 🚀 Desktop Organizer & Batch Renamer

> **Kiro Week 2 Challenge - Lazy Automation**  
> *"I hate a messy desktop and manually renaming files, so I built a tool that organizes and renames files automatically."*

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)](tests/)

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage Examples](#usage-examples)
- [Safety Features](#safety-features)
- [Project Structure](#project-structure)
- [Testing](#testing)
- [Contributing](#contributing)
- [License](#license)

## 🎯 Overview

**Desktop Organizer & Batch Renamer** is a Python automation tool that solves two common frustrations:
1. **Messy directories** with files scattered everywhere
2. **Tedious manual file renaming** tasks

This tool provides:
- **Intelligent file organization** by category (Images, Videos, Documents, Audio, Archives, Code, Others)
- **Powerful batch renaming** with sequential numbering, date-based naming, and find-replace
- **Safety-first design** with dry-run mode and full undo capability
- **Manifest-based operations** that can be completely reversed

## ✨ Features

### 🗂️ Desktop/Folder Organizer
- ✅ Automatically categorize files by extension
- ✅ Move files into organized category folders
- ✅ Smart conflict resolution (appends numbers to duplicates)
- ✅ Skip locked/in-use files gracefully
- ✅ Preserve file timestamps and metadata
- ✅ Support for 70+ file extensions across 7 categories

### 📝 Batch Renamer
- ✅ Sequential numbering (`photo_001.jpg`, `photo_002.jpg`, ...)
- ✅ Date-based naming (`report_2025_12_07.pdf`)
- ✅ Find and replace in filenames
- ✅ Custom patterns with placeholders
- ✅ Filter by file type (e.g., only rename `.jpg` files)
- ✅ Preview before applying changes

### 🛡️ Safety Features
- ✅ **Dry-run mode by default** - preview before making changes
- ✅ **Manifest generation** - every operation is logged
- ✅ **Complete undo** - reverse any operation using manifests
- ✅ **Hash verification** - ensure file integrity
- ✅ **No automatic deletion** - files are only moved or renamed
- ✅ **Confirmation prompts** - double-check before applying changes

## 📦 Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Setup

1. **Clone or download the repository:**
```bash
cd Kiro_week_2_challenge
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Verify installation:**
```bash
python main.py --version
```

## 🚀 Quick Start

### Organize Your Desktop (Dry-Run)
```bash
# Preview what would happen (SAFE - no changes made)
python main.py --source "C:\Users\YourName\Desktop" --dry-run
```

### Actually Organize Your Desktop
```bash
# Apply the changes
python main.py --source "C:\Users\YourName\Desktop" --apply
```

### Batch Rename Photos
```bash
# Preview rename
python main.py --source "C:\Photos" --rename --pattern "vacation_{num}" --dry-run

# Apply rename
python main.py --source "C:\Photos" --rename --pattern "vacation_{num}" --apply
```

### Undo Any Operation
```bash
# Undo using the generated manifest
python main.py --undo manifests/manifest_2025_12_07_21_30_45.json
```

## 📚 Usage Examples

### Example 1: Organize Downloads Folder

**Step 1: Preview (Dry-Run)**
```bash
python main.py --source "D:\Downloads" --dry-run
```

**Output:**
```
================================================================================
ℹ [DRY RUN] Organizing files in: D:\Downloads
ℹ Found 47 files to organize
ℹ   🖼️  Would move: photo.jpg → Images/photo.jpg
ℹ   📄 Would move: report.pdf → Documents/report.pdf
ℹ   🎬 Would move: video.mp4 → Videos/video.mp4
...
ℹ DRY RUN COMPLETE: Would organize 47 files
ℹ Run with --apply flag to actually move files
================================================================================
```

**Step 2: Apply Changes**
```bash
python main.py --source "D:\Downloads" --apply
```

### Example 2: Rename Photos with Sequential Numbers

```bash
python main.py --source "C:\Vacation_Photos" --rename --pattern "hawaii_{num}" --apply
```

**Before:**
```
IMG_001.jpg
IMG_002.jpg
IMG_003.jpg
```

**After:**
```
hawaii_001.jpg
hawaii_002.jpg
hawaii_003.jpg
```

### Example 3: Date-Based Document Naming

```bash
python main.py --source "C:\Reports" --rename --pattern "monthly_report_{date}" --apply
```

**Before:**
```
report.pdf
summary.pdf
```

**After:**
```
monthly_report_2025_12_07.pdf
monthly_report_2025_12_07_2.pdf
```

### Example 4: Find and Replace

```bash
python main.py --source "C:\Files" --rename --find "draft" --replace "final" --apply
```

**Before:**
```
draft_proposal.docx
draft_budget.xlsx
```

**After:**
```
final_proposal.docx
final_budget.xlsx
```

### Example 5: Filter by File Type

```bash
# Only rename JPG files, ignore others
python main.py --source "C:\Photos" --rename --pattern "photo_{num}" --filter "*.jpg" --apply
```

## 🛡️ Safety Features Explained

### Dry-Run Mode (Default)
Every command runs in dry-run mode by default. You'll see exactly what would happen without any changes being made.

```bash
# These are equivalent (both dry-run)
python main.py --source "PATH" --dry-run
python main.py --source "PATH"
```

### Manifest System
Every `--apply` operation creates a manifest file:

```json
{
  "version": "1.0",
  "timestamp": "2025-12-07T21:30:45",
  "operation_type": "organize",
  "source_path": "C:\\Users\\Desktop",
  "operations": [
    {
      "source": "C:\\Users\\Desktop\\photo.jpg",
      "destination": "C:\\Users\\Desktop\\Images\\photo.jpg",
      "hash": "a1b2c3d4e5f6...",
      "size": 1024000
    }
  ]
}
```

### Undo Operations
Use the manifest to completely reverse any operation:

```bash
# List all available manifests
python main.py --list-manifests

# Undo a specific operation
python main.py --undo manifests/manifest_2025_12_07_21_30_45.json
```

The undo process:
1. Verifies file hashes (ensures files haven't been modified)
2. Moves files back to original locations
3. Restores original filenames
4. Reports any issues

## 📁 Project Structure

```
Kiro_week_2_challenge/
├── .kiro/
│   ├── metadata.json          # Project metadata for Kiro submission
│   └── how_to_run.txt         # Detailed usage instructions
├── src/
│   ├── __init__.py           # Package initialization
│   ├── organizer.py          # File organization logic
│   ├── renamer.py            # Batch renaming logic
│   ├── manifest.py           # Manifest management & undo
│   └── utils.py              # Utility functions
├── config/
│   └── file_categories.json  # File type categorization rules
├── tests/
│   ├── __init__.py
│   ├── test_organizer.py     # Organizer unit tests
│   ├── test_renamer.py       # Renamer unit tests
│   └── fixtures/             # Test sample files
│       ├── sample1.jpg
│       ├── sample1.txt
│       ├── sample2.pdf
│       └── sample3.py
├── demos/
│   └── demo_screenshot.png   # Demo screenshot
├── manifests/                # Generated manifest files (created at runtime)
├── main.py                   # CLI entry point
├── README.md                 # This file
├── requirements.txt          # Python dependencies
└── LICENSE                   # MIT License
```

## 🧪 Testing

### Run All Tests
```bash
pytest
```

### Run with Verbose Output
```bash
pytest -v
```

### Run Specific Test File
```bash
pytest tests/test_organizer.py
pytest tests/test_renamer.py
```

### Run with Coverage Report
```bash
pytest --cov=src --cov-report=html tests/
```

### Test Coverage
- ✅ File categorization logic
- ✅ Dry-run vs apply modes
- ✅ Conflict resolution
- ✅ Sequential numbering
- ✅ Date-based naming
- ✅ Find and replace
- ✅ Manifest generation and undo
- ✅ Edge cases and error handling

## 🎨 File Categories

| Category | Extensions | Description |
|----------|-----------|-------------|
| **Images** | `.jpg`, `.png`, `.gif`, `.bmp`, `.svg`, `.webp`, etc. | Photos and graphics |
| **Videos** | `.mp4`, `.avi`, `.mkv`, `.mov`, `.wmv`, etc. | Video files |
| **Documents** | `.pdf`, `.doc`, `.docx`, `.txt`, `.xlsx`, etc. | Text and office documents |
| **Audio** | `.mp3`, `.wav`, `.flac`, `.aac`, `.ogg`, etc. | Music and audio files |
| **Archives** | `.zip`, `.rar`, `.7z`, `.tar`, `.gz`, etc. | Compressed archives |
| **Code** | `.py`, `.js`, `.html`, `.css`, `.java`, etc. | Source code files |
| **Executables** | `.exe`, `.msi`, `.app`, `.deb`, `.apk`, etc. | Executable programs |
| **Others** | Everything else | Unrecognized file types |

## 🔧 Configuration

Edit `config/file_categories.json` to:
- Add new file extensions
- Create custom categories
- Change category icons
- Modify behavior settings

```json
{
  "categories": {
    "CustomCategory": {
      "extensions": [".custom", ".special"],
      "color": "🎯"
    }
  }
}
```

## 📖 Additional Documentation

- See `.kiro/how_to_run.txt` for comprehensive usage guide
- See `tests/` for code examples and usage patterns
- See `examples/` for advanced usage scenarios

## 🐛 Troubleshooting

### Permission Denied Errors
- Close programs using the files
- Run as Administrator
- Check file permissions

### Files Not Moving
- Verify source path exists
- Check disk space
- Ensure files aren't locked

### Undo Not Working
- Verify manifest file exists
- Check that files haven't been manually moved
- Ensure destination paths are accessible

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Uday Kumar**  
Kiro Week 2 Challenge - AI for Bharat Program

## 🙏 Acknowledgments

- AI for Bharat Program
- Kiro Week 2 Challenge organizers
- Python community for excellent libraries

---

## 🎯 Why This Project?

**Problem:** I'm tired of:
- Messy desktops with files everywhere
- Spending time manually sorting files into folders
- Tedious batch renaming tasks
- Fear of breaking things when reorganizing

**Solution:** This tool automates the boring stuff:
- ✅ One command to organize entire directories
- ✅ Safe dry-run mode to preview changes
- ✅ Powerful batch rename with patterns
- ✅ Complete undo if something goes wrong
- ✅ Never lose files or data

**Result:** 
- 🚀 Clean, organized folders in seconds
- 🎯 Consistent file naming schemes
- 🛡️ Safe, reversible operations
- ⏱️ Save hours of manual work

---

**Made with ❤️ for the Kiro Week 2 Challenge**
