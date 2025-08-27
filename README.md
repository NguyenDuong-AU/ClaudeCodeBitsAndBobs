# Unicode Character Cleanup Script

A comprehensive Python utility to remove Unicode characters and emojis from text files, specifically designed to fix Windows console encoding issues and prepare code files for systems with limited Unicode support.

## Overview

This script removes problematic Unicode characters from code files while preserving the functionality and readability of your source code. It's particularly useful for resolving Windows console 'charmap' codec errors and ensuring code compatibility across different systems and environments.

## Features

### 🎯 Smart File Processing
- **Selective Processing**: By default, only processes code files (`.py`, `.js`, `.ts`, etc.) and skips documentation files to preserve intentional Unicode
- **Custom Extensions**: Support for custom file type filtering
- **Binary File Detection**: Automatically skips binary files, images, and system directories

### 🔄 Comprehensive Character Replacement
- **500+ Unicode Mappings**: Extensive replacement dictionary covering:
  - Arrows (`→` → ` -> `, `←` → ` <- `)
  - Checkmarks (`✓` → `[DONE]`, `❌` → `[ERROR]`)
  - Emojis (`🚀` → `[ROCKET]`, `💡` → `[IDEA]`)
  - Mathematical symbols (`±` → `+/-`, `≠` → `!=`)
  - Currency symbols (`€` → `EUR`, `£` → `GBP`)
  - Greek letters (`α` → `alpha`, `β` → `beta`)
  - Smart quotes (`"` → `"`, `'` → `'`)

### 🛡️ Safe Operations
- **Encoding Fallback**: Handles files with various encodings (`utf-8`, `latin-1`, `cp1252`, `iso-8859-1`)
- **Self-Protection**: Never modifies itself during processing
- **Dry Run Mode**: Preview changes without modifying files
- **Backup-Friendly**: Only writes files when changes are needed

## Installation

No additional dependencies required - uses only Python standard library modules.

```bash
# Clone or download the script
curl -O https://raw.githubusercontent.com/NguyenDuong-AU/ClaudeCodeBitsAndBobs/main/unicode_cleanup.py

# Or clone the entire repository
git clone https://github.com/NguyenDuong-AU/ClaudeCodeBitsAndBobs.git
cd ClaudeCodeBitsAndBobs
```

## Usage

### Basic Usage
```bash
# Clean Unicode from all code files (default behavior)
python unicode_cleanup.py

# Preview changes without modifying files
python unicode_cleanup.py --dry-run

# Clean specific file types only
python unicode_cleanup.py .py .js .ts

# Include text/documentation files (normally skipped)
python unicode_cleanup.py --include-text

# Process ALL file types
python unicode_cleanup.py --all
```

### Command Line Options

| Option | Description |
|--------|-------------|
| `extensions` | Specific file extensions to process (e.g., `.py .js .ts`) |
| `--include-text` | Also process text/documentation files (`.txt`, `.md`, etc.) |
| `--all` | Process ALL file types (both code and text files) |
| `--dry-run` | Show what would be processed without making changes |

### Examples

```bash
# Clean only Python and JavaScript files
python unicode_cleanup.py .py .js

# Preview all changes before applying
python unicode_cleanup.py --dry-run --all

# Clean code files and documentation
python unicode_cleanup.py --include-text

# Clean only specific extensions with preview
python unicode_cleanup.py .py .tsx --dry-run
```

## File Type Handling

### Code Files (Cleaned by Default)
- **Python**: `.py`
- **JavaScript/TypeScript**: `.js`, `.ts`, `.jsx`, `.tsx`
- **Web**: `.html`, `.css`, `.xml`, `.json`
- **Scripting**: `.sh`, `.bat`, `.ps1`, `.sql`
- **Compiled Languages**: `.java`, `.c`, `.cpp`, `.cs`, `.go`, `.rs`
- **Configuration**: `.yaml`, `.yml`

### Text Files (Skipped by Default)
- **Documentation**: `.md`, `.txt`, `.rst`
- **Data**: `.log`, `.csv`, `.tsv`
- **Config**: `.cfg`, `.conf`, `.ini`, `.toml`

### Always Skipped
- Binary files (images, executables, databases)
- Hidden files and directories (`.git`, `__pycache__`)
- The script itself

## Character Replacement Examples

| Unicode | Replacement | Description |
|---------|-------------|-------------|
| `→` | ` -> ` | Right arrow |
| `✓` | `[DONE]` | Check mark |
| `🚀` | `[ROCKET]` | Rocket emoji |
| `"` | `"` | Smart quotes |
| `±` | `+/-` | Plus-minus |
| `€` | `EUR` | Euro symbol |
| `α` | `alpha` | Greek alpha |

## Output Examples

```
Unicode Character Cleanup Script
==================================================
Processing CODE files ONLY (.py, .js, .ts, etc.)...
TEXT/documentation files (.txt, .md, etc.) will be SKIPPED to preserve Unicode
Scanning for files to clean...
Found 15 files to process.

[DONE] ./src/main.py: Cleaned 8 Unicode characters
[OK] ./src/utils.js: No Unicode characters found
[DONE] ./scripts/deploy.sh: Cleaned 3 Unicode characters
[ERROR] ./locked/file.py: Permission denied

==================================================
PROCESSING COMPLETE!
Files processed: 15
Files cleaned: 3
Errors: 1

3 files had Unicode characters removed.
```

## Common Use Cases

1. **Windows Console Issues**: Fix `UnicodeEncodeError: 'charmap' codec can't encode character` errors
2. **Cross-Platform Compatibility**: Ensure code works on systems with limited Unicode support
3. **Legacy System Support**: Prepare code for deployment on older systems
4. **Code Review Prep**: Clean up Unicode that might cause display issues in code review tools
5. **Build Pipeline**: Integrate into CI/CD to ensure consistent character encoding

## Technical Details

- **Language**: Python 3.6+
- **Dependencies**: None (uses only standard library)
- **Performance**: Processes files in-place with minimal memory footprint
- **Safety**: Multiple encoding fallbacks prevent data loss
- **Scope**: Recursive directory processing with intelligent file filtering

## Error Handling

The script gracefully handles:
- Files with different encodings
- Permission-denied files
- Binary files mixed with text files
- Network drives and special file systems
- Corrupted or locked files

## Contributing

Issues and pull requests are welcome! Please feel free to:
- Report bugs or encoding issues
- Suggest additional Unicode character mappings
- Propose new features or improvements
- Share use cases and feedback

## License

This project is released into the public domain. Feel free to use, modify, and distribute as needed.

## Author

Created for fixing Unicode-related encoding issues in development workflows. Part of the ClaudeCodeBitsAndBobs collection of utility scripts.