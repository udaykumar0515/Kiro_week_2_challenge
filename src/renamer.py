"""
Batch Renamer Module

This module provides functionality to rename files in batch using various patterns:
- Sequential numbering
- Date-based naming
- Find and replace
- Custom patterns
"""

import os
import re
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple, Optional
from src.utils import safe_move, hash_file, log_info, log_warning, log_error, log_success


def generate_sequential_name(pattern: str, index: int, extension: str) -> str:
    """
    Generate filename with sequential numbering.
    
    Args:
        pattern: Pattern string containing {num} placeholder
        index: Sequential number
        extension: File extension
        
    Returns:
        Generated filename
    """
    # Support different numbering formats
    if '{num}' in pattern:
        num_str = f"{index:03d}"  # Zero-padded 3 digits
        filename = pattern.replace('{num}', num_str)
    elif '{n}' in pattern:
        filename = pattern.replace('{n}', str(index))
    else:
        filename = f"{pattern}_{index:03d}"
    
    return f"{filename}{extension}"


def generate_date_name(pattern: str, index: int, extension: str, date: Optional[datetime] = None) -> str:
    """
    Generate filename with date.
    
    Args:
        pattern: Pattern string containing {date} placeholder
        index: Sequential number for duplicates
        extension: File extension
        date: Date to use (defaults to current date)
        
    Returns:
        Generated filename
    """
    if date is None:
        date = datetime.now()
    
    date_str = date.strftime("%Y_%m_%d")
    
    if '{date}' in pattern:
        filename = pattern.replace('{date}', date_str)
    else:
        filename = f"{pattern}_{date_str}"
    
    # Add index if not the first file
    if index > 1:
        filename = f"{filename}_{index}"
    
    return f"{filename}{extension}"


def find_and_replace(filename: str, find: str, replace: str) -> str:
    """
    Find and replace in filename.
    
    Args:
        filename: Original filename
        find: String to find
        replace: String to replace with
        
    Returns:
        Modified filename
    """
    name = Path(filename).stem
    ext = Path(filename).suffix
    
    new_name = name.replace(find, replace)
    return f"{new_name}{ext}"


def preview_rename(
    source_path: str,
    pattern: Optional[str] = None,
    find: Optional[str] = None,
    replace: Optional[str] = None,
    filter_pattern: str = "*",
    start_index: int = 1
) -> List[Dict]:
    """
    Preview file renaming without actual changes.
    
    Args:
        source_path: Path to directory containing files
        pattern: Rename pattern ({num}, {date})
        find: String to find (for find-replace mode)
        replace: String to replace with
        filter_pattern: Glob pattern to filter files
        start_index: Starting index for sequential numbering
        
    Returns:
        List of rename operations
    """
    source = Path(source_path).resolve()
    
    if not source.exists():
        log_error(f"Source path does not exist: {source_path}")
        return []
    
    if not source.is_dir():
        log_error(f"Source path is not a directory: {source_path}")
        return []
    
    # Get list of files matching filter
    files = sorted(source.glob(filter_pattern))
    files = [f for f in files if f.is_file()]
    
    if not files:
        log_warning(f"No files found matching pattern: {filter_pattern}")
        return []
    
    operations = []
    index = start_index
    used_names = {}  # Track used filenames to handle conflicts
    
    for file_path in files:
        old_name = file_path.name
        extension = file_path.suffix
        
        # Generate new name based on mode
        if find is not None and replace is not None:
            # Find and replace mode
            new_name = find_and_replace(old_name, find, replace)
        elif pattern:
            # Pattern mode
            if '{date}' in pattern:
                new_name = generate_date_name(pattern, 1, extension)
            elif '{num}' in pattern or '{n}' in pattern:
                new_name = generate_sequential_name(pattern, index, extension)
            else:
                # Custom pattern without placeholders
                new_name = f"{pattern}_{index:03d}{extension}"
            index += 1
        else:
            log_error("No pattern or find-replace specified")
            return []
        
        # Handle duplicate names
        if new_name in used_names:
            base = Path(new_name).stem
            ext = Path(new_name).suffix
            counter = 2
            
            while new_name in used_names:
                new_name = f"{base}_{counter}{ext}"
                counter += 1
        
        used_names[new_name] = True
        
        new_path = source / new_name
        
        operations.append({
            'source': str(file_path),
            'destination': str(new_path),
            'old_name': old_name,
            'new_name': new_name,
            'changed': old_name != new_name
        })
    
    return operations


def rename_files(
    source_path: str,
    pattern: Optional[str] = None,
    find: Optional[str] = None,
    replace: Optional[str] = None,
    filter_pattern: str = "*",
    dry_run: bool = True,
    start_index: int = 1
) -> Tuple[List[Dict], List[Dict]]:
    """
    Rename files in batch.
    
    Args:
        source_path: Path to directory containing files
        pattern: Rename pattern ({num}, {date})
        find: String to find (for find-replace mode)
        replace: String to replace with
        filter_pattern: Glob pattern to filter files
        dry_run: If True, only preview changes
        start_index: Starting index for sequential numbering
        
    Returns:
        Tuple of (successful_operations, failed_operations)
    """
    log_info(f"{'[DRY RUN] ' if dry_run else ''}Batch renaming files in: {source_path}")
    
    if pattern:
        log_info(f"Pattern: {pattern}")
    if find and replace:
        log_info(f"Find: '{find}' → Replace: '{replace}'")
    
    # Get preview of operations
    operations = preview_rename(source_path, pattern, find, replace, filter_pattern, start_index)
    
    if not operations:
        log_warning("No files to rename")
        return [], []
    
    # Filter out unchanged files
    changed_ops = [op for op in operations if op['changed']]
    unchanged_count = len(operations) - len(changed_ops)
    
    if unchanged_count > 0:
        log_info(f"Skipping {unchanged_count} files (no change needed)")
    
    if not changed_ops:
        log_warning("No files need renaming")
        return [], []
    
    log_info(f"Files to rename: {len(changed_ops)}")
    print()
    
    successful_ops = []
    failed_ops = []
    
    for operation in changed_ops:
        try:
            source_file = Path(operation['source'])
            dest_file = Path(operation['destination'])
            
            if dry_run:
                log_info(f"  {operation['old_name']} → {operation['new_name']}")
                successful_ops.append(operation)
            else:
                # Calculate hash before rename
                operation['hash'] = hash_file(str(source_file))
                operation['size'] = source_file.stat().st_size
                
                # Perform rename
                success = safe_move(str(source_file), str(dest_file))
                
                if success:
                    log_success(f"  ✓ {operation['old_name']} → {operation['new_name']}")
                    successful_ops.append(operation)
                else:
                    log_error(f"  ✗ Failed: {operation['old_name']}")
                    operation['error'] = 'Rename operation failed'
                    failed_ops.append(operation)
                    
        except PermissionError:
            log_warning(f"  ⚠️  Permission denied: {operation['old_name']}")
            operation['error'] = 'Permission denied'
            failed_ops.append(operation)
        except Exception as e:
            log_error(f"  ✗ Error renaming {operation['old_name']}: {str(e)}")
            operation['error'] = str(e)
            failed_ops.append(operation)
    
    # Summary
    print("\n" + "="*80)
    if dry_run:
        log_info(f"DRY RUN COMPLETE: Would rename {len(successful_ops)} files")
        if failed_ops:
            log_warning(f"Would skip {len(failed_ops)} files due to errors")
        log_info("Run with --apply flag to actually rename files")
    else:
        log_success(f"RENAME COMPLETE: {len(successful_ops)} files renamed")
        if failed_ops:
            log_warning(f"{len(failed_ops)} files skipped due to errors")
    print("="*80 + "\n")
    
    return successful_ops, failed_ops


def rename(
    source_path: str,
    pattern: Optional[str] = None,
    find: Optional[str] = None,
    replace: Optional[str] = None,
    filter_pattern: str = "*",
    dry_run: bool = True
) -> Dict:
    """
    Main entry point for batch renaming.
    
    Args:
        source_path: Path to directory containing files
        pattern: Rename pattern
        find: String to find
        replace: String to replace with
        filter_pattern: Glob pattern to filter files
        dry_run: If True, only preview changes
        
    Returns:
        Dictionary containing operation results
    """
    successful, failed = rename_files(
        source_path,
        pattern,
        find,
        replace,
        filter_pattern,
        dry_run
    )
    
    return {
        'success': True,
        'dry_run': dry_run,
        'operations': successful,
        'failed': failed,
        'total_files': len(successful) + len(failed),
        'successful_count': len(successful),
        'failed_count': len(failed)
    }
