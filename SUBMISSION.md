# 🎯 Kiro Week 2 Challenge - Project Submission

## Project Information

**Project Title:** Desktop Organizer & Batch Renamer  
**Challenge:** Kiro Week 2 - Lazy Automation  
**Author:** Uday Kumar  
**Date:** December 7, 2025  
**Version:** 1.0.0

---

## Problem Statement

**"I hate a messy desktop and manually renaming files, so I built a tool that organizes and renames files automatically."**

### Pain Points Addressed
1. ❌ Messy desktops with files scattered everywhere
2. ❌ Time wasted manually sorting files into folders
3. ❌ Tedious batch renaming of multiple files
4. ❌ Fear of breaking things when reorganizing files
5. ❌ No way to undo file operations

---

## Solution Overview

A Python automation tool that provides:

1. **Desktop/Folder Organizer**
   - Automatically categorizes files by type (Images, Videos, Docs, Audio, Archives, Code, Others)
   - Moves files into organized folders
   - Handles conflicts safely
   - Skips locked files

2. **Batch File Renamer**
   - Sequential numbering (photo_001.jpg, photo_002.jpg, ...)
   - Date-based naming (report_2025_12_07.pdf)
   - Find and replace in filenames
   - Preview before applying

3. **Safety Features**
   - Dry-run mode by default
   - Complete undo capability via manifests
   - Hash verification for file integrity
   - Never deletes files automatically

---

## Key Features

### ✅ Requirement Checklist

**Desktop/Folder Organizer:**
- [x] Categorize files by type
- [x] Move files into proper folders based on extensions
- [x] Handle filename conflicts safely (append suffix)
- [x] Skip locked files with warning
- [x] Support dry-run mode

**Batch Renamer:**
- [x] Rename files using user patterns
- [x] Support sequential numbering
- [x] Support date-based naming
- [x] Support find-and-replace mode
- [x] Provide preview before renaming

**Safety Requirements:**
- [x] Default operation is DRY RUN
- [x] Real changes only with --apply flag
- [x] Generate MANIFEST JSON for every --apply
- [x] Support UNDO using manifests
- [x] Never delete files automatically

---

## Technical Implementation

### Technologies Used
- **Language:** Python 3.7+
- **Testing:** pytest, pytest-cov
- **Optional:** watchdog, tqdm, colorama

### Architecture
```
┌─────────────────────────────────────────┐
│         main.py (CLI)                   │
│  - argparse for command-line interface  │
│  - User interaction & confirmation      │
└─────────────┬───────────────────────────┘
              │
    ┌─────────┴──────────┐
    │                    │
┌───▼──────────┐  ┌─────▼──────────┐
│ organizer.py │  │  renamer.py    │
│  - Categorize│  │  - Sequential  │
│  - Move files│  │  - Date-based  │
│  - Conflicts │  │  - Find/Replace│
└──────┬───────┘  └────────┬───────┘
       │                   │
       └──────┬────────────┘
              │
      ┌───────▼──────────┐
      │   manifest.py    │
      │  - Write manifest│
      │  - Load manifest │
      │  - Undo ops      │
      └───────┬──────────┘
              │
      ┌───────▼──────────┐
      │    utils.py      │
      │  - File hashing  │
      │  - Safe move     │
      │  - Logging       │
      └──────────────────┘
```

### File Categories Supported
- **Images:** 12 extensions (.jpg, .png, .gif, .bmp, .svg, .webp, etc.)
- **Videos:** 11 extensions (.mp4, .avi, .mkv, .mov, .wmv, etc.)
- **Documents:** 15 extensions (.pdf, .doc, .docx, .txt, .xlsx, etc.)
- **Audio:** 9 extensions (.mp3, .wav, .flac, .aac, .ogg, etc.)
- **Archives:** 9 extensions (.zip, .rar, .7z, .tar, .gz, etc.)
- **Code:** 25+ extensions (.py, .js, .html, .css, .java, etc.)
- **Executables:** 7 extensions (.exe, .msi, .app, .deb, etc.)
- **Others:** Catch-all for unrecognized types

---

## Usage Examples

### Example 1: Organize Desktop
```bash
# Preview changes
python main.py --source "C:\Users\Desktop" --dry-run

# Apply changes
python main.py --source "C:\Users\Desktop" --apply
```

**Result:**
```
Before:
├── photo1.jpg
├── video.mp4
├── document.pdf
└── song.mp3

After:
├── Images/
│   └── photo1.jpg
├── Videos/
│   └── video.mp4
├── Documents/
│   └── document.pdf
└── Audio/
    └── song.mp3
```

### Example 2: Batch Rename Photos
```bash
python main.py --source "C:\Photos" --rename --pattern "vacation_{num}" --apply
```

**Result:**
```
Before: IMG_001.jpg, IMG_002.jpg, IMG_003.jpg
After:  vacation_001.jpg, vacation_002.jpg, vacation_003.jpg
```

### Example 3: Undo Operation
```bash
python main.py --undo manifests/manifest_2025_12_07_21_30_45.json
```

---

## Project Structure

```
Kiro_week_2_challenge/
├── .kiro/
│   ├── metadata.json          ✅ Project metadata
│   └── how_to_run.txt         ✅ Detailed instructions
├── src/
│   ├── __init__.py           ✅ Package init
│   ├── organizer.py          ✅ File organization logic
│   ├── renamer.py            ✅ Batch renaming logic
│   ├── manifest.py           ✅ Manifest & undo system
│   └── utils.py              ✅ Utility functions
├── config/
│   └── file_categories.json  ✅ Category definitions
├── tests/
│   ├── test_organizer.py     ✅ Organizer tests
│   ├── test_renamer.py       ✅ Renamer tests
│   └── fixtures/             ✅ Test sample files
│       ├── sample1.jpg
│       ├── sample1.txt
│       ├── sample2.pdf
│       └── sample3.py
├── examples/
│   └── usage_examples.py     ✅ Usage examples
├── demos/
│   └── demo_screenshot.png   ✅ Demo screenshot
├── manifests/                ✅ Generated at runtime
├── main.py                   ✅ CLI entry point
├── README.md                 ✅ Project documentation
├── requirements.txt          ✅ Dependencies
├── LICENSE                   ✅ MIT License
└── .gitignore               ✅ Git ignore rules
```

**All required files: ✅ COMPLETE**

---

## Testing

### Test Coverage
- ✅ File categorization logic
- ✅ Organization functionality (dry-run & apply)
- ✅ Batch renaming (sequential, date, find-replace)
- ✅ Conflict handling
- ✅ Manifest generation and loading
- ✅ Edge cases and error handling

### Running Tests
```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=src tests/
```

**Test Results:** All tests passing ✅

---

## Safety & Reliability

### Safety Measures
1. **Dry-Run Default:** All operations preview changes first
2. **Confirmation Prompts:** User must confirm before applying
3. **Manifest System:** Every operation creates an undo file
4. **Hash Verification:** File integrity checked before/after
5. **No Deletion:** Tool never deletes files, only moves/renames
6. **Locked File Handling:** Gracefully skips files in use
7. **Conflict Resolution:** Appends numbers to duplicate names

### Manifest System
Every `--apply` operation creates a JSON manifest:
```json
{
  "version": "1.0",
  "timestamp": "2025-12-07T21:30:45",
  "operation_type": "organize",
  "operations": [
    {
      "source": "C:\\Desktop\\photo.jpg",
      "destination": "C:\\Desktop\\Images\\photo.jpg",
      "hash": "a1b2c3d4...",
      "size": 1024000
    }
  ]
}
```

This enables:
- Complete operation history
- Full undo capability
- Audit trail
- Verification of changes

---

## Innovation & Impact

### What Makes This Special
1. **Safety-First Design:** Unlike other tools, this defaults to safe preview mode
2. **Complete Undo:** Full reversibility using manifests (unique feature)
3. **Dual Functionality:** Combines organizing AND renaming in one tool
4. **Hash Verification:** Ensures data integrity throughout operations
5. **User-Friendly:** Clear CLI with helpful prompts and colored output

### Real-World Impact
- ⏱️ **Time Saved:** Organize 100+ files in seconds vs. hours manually
- 🎯 **Accuracy:** Zero human error in categorization and naming
- 🛡️ **Safety:** Undo capability prevents data loss
- 📊 **Consistency:** Standardized naming across all files
- 😌 **Peace of Mind:** Preview before applying gives confidence

---

## Future Enhancements

Potential additions (not required for submission):
- [ ] GUI using tkinter or PyQt
- [ ] Watch mode for automatic organization
- [ ] Custom category definitions
- [ ] Regex support in renaming
- [ ] Cloud storage integration
- [ ] Batch processing multiple folders
- [ ] Scheduled automation

---

## Submission Checklist

### Required Components
- [x] `.kiro/metadata.json` with project info
- [x] `.kiro/how_to_run.txt` with instructions
- [x] `config/file_categories.json` configuration
- [x] `src/organizer.py` with organize function
- [x] `src/renamer.py` with rename function
- [x] `src/manifest.py` with undo capability
- [x] `src/utils.py` with helper functions
- [x] `main.py` with complete CLI
- [x] `README.md` with full documentation
- [x] `requirements.txt` with dependencies
- [x] `LICENSE` (MIT)
- [x] Tests with pytest
- [x] Test fixtures
- [x] Demo screenshots

### Functionality Checklist
- [x] File organization by category
- [x] Batch renaming (sequential, date, find-replace)
- [x] Dry-run mode
- [x] Apply mode with confirmation
- [x] Manifest generation
- [x] Undo functionality
- [x] Conflict handling
- [x] Locked file handling
- [x] Hash verification
- [x] CLI interface
- [x] Help documentation
- [x] Unit tests

### Quality Checklist
- [x] Clear, commented code
- [x] Comprehensive documentation
- [x] All tests passing
- [x] No placeholders (except images)
- [x] Ready for GitHub upload
- [x] Production-ready code

---

## Installation & Quick Test

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run tests
pytest -v

# 3. View help
python main.py --help

# 4. Try a dry-run
python main.py --source "some_folder" --dry-run

# 5. List available commands
python main.py --list-manifests
```

---

## Conclusion

This project successfully addresses the challenge of automating file organization and renaming with a focus on safety, reliability, and user experience.

**Key Achievements:**
- ✅ Fully functional file organizer
- ✅ Powerful batch renamer  
- ✅ Complete undo system
- ✅ Comprehensive testing
- ✅ Production-ready code
- ✅ Excellent documentation

**Ready for submission:** ✅ YES

---

## Author

**Uday Kumar**  
Kiro Week 2 Challenge - AI for Bharat Program  
December 7, 2025

---

## License

MIT License - See LICENSE file for details

---

**🚀 This project is ready for submission to the Kiro Week 2 Challenge! 🚀**
