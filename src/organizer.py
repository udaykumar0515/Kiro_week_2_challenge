"""
Desktop/Folder Organizer Module

This module provides functionality to organize files into categorized folders
based on their file extensions.
"""

import os
import json
import shutil
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from src.utils import get_category, safe_move, hash_file, log_info, log_warning, log_error, log_success


def load_categories(config_path: str = "config/file_categories.json") -> Dict:
    """Load file categories from configuration file."""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return config['categories']
    except FileNotFoundError:
        log_error(f"Configuration file not found: {config_path}")
        return {}
    except json.JSONDecodeError as e:
        log_error(f"Invalid JSON in configuration file: {e}")
        return {}


def scan_directory(source_path: str, skip_hidden: bool = True) -> List[Path]:
    """
    Scan directory and return list of files to organize.
    
    Args:
        source_path: Path to directory to scan
        skip_hidden: Whether to skip hidden files
        
    Returns:
        List of Path objects for files to organize
    """
    source = Path(source_path)
    
    if not source.exists():
        log_error(f"Source path does not exist: {source_path}")
        return []
    
    if not source.is_dir():
        log_error(f"Source path is not a directory: {source_path}")
        return []
    
    files = []
    category_names = set(load_categories().keys())
    
    for item in source.iterdir():
        # Skip if it's a directory
        if item.is_dir():
            # Skip category folders we created
            if item.name in category_names:
                continue
            # Skip hidden directories
            if skip_hidden and item.name.startswith('.'):
                continue
            continue
        
        # Skip hidden files
        if skip_hidden and item.name.startswith('.'):
            continue
        
        # Skip system files
        if item.name in ['desktop.ini', 'thumbs.db', '.DS_Store']:
            continue
            
        files.append(item)
    
    return files


def organize_files(
    source_path: str,
    dry_run: bool = True,
    skip_hidden: bool = True
) -> Tuple[List[Dict], List[Dict]]:
    """
    Organize files in source directory into categorized folders.
    
    Args:
        source_path: Path to directory to organize
        dry_run: If True, only simulate changes without moving files
        skip_hidden: Whether to skip hidden files
        
    Returns:
        Tuple of (successful_operations, failed_operations)
    """
    source = Path(source_path).resolve()
    categories = load_categories()
    
    if not categories:
        log_error("No categories loaded. Cannot organize files.")
        return [], []
    
    log_info(f"{'[DRY RUN] ' if dry_run else ''}Organizing files in: {source}")
    
    files = scan_directory(str(source), skip_hidden)
    
    if not files:
        log_warning("No files found to organize.")
        return [], []
    
    log_info(f"Found {len(files)} files to organize")
    
    successful_ops = []
    failed_ops = []
    
    for file_path in files:
        try:
            category = get_category(file_path.suffix, categories)
            category_folder = source / category
            
            # Create category folder if it doesn't exist
            if not dry_run:
                category_folder.mkdir(exist_ok=True)
            
            # Determine destination path
            dest_path = category_folder / file_path.name
            
            # Handle filename conflicts
            if dest_path.exists() and dest_path != file_path:
                base_name = file_path.stem
                extension = file_path.suffix
                counter = 1
                
                while dest_path.exists():
                    new_name = f"{base_name}_{counter}{extension}"
                    dest_path = category_folder / new_name
                    counter += 1
                    
                    if counter > 1000:  # Safety limit
                        raise Exception("Too many filename conflicts")
            
            # Skip if source and destination are the same
            if file_path == dest_path:
                continue
            
            # Calculate file hash before move
            file_hash = hash_file(str(file_path)) if not dry_run else "dry_run"
            
            operation = {
                'source': str(file_path),
                'destination': str(dest_path),
                'category': category,
                'hash': file_hash,
                'size': file_path.stat().st_size,
                'extension': file_path.suffix
            }
            
            if dry_run:
                emoji = categories.get(category, {}).get('color', '📁')
                log_info(f"  {emoji} Would move: {file_path.name} → {category}/{dest_path.name}")
                successful_ops.append(operation)
            else:
                # Perform actual move
                success = safe_move(str(file_path), str(dest_path))
                
                if success:
                    emoji = categories.get(category, {}).get('color', '📁')
                    log_success(f"  {emoji} Moved: {file_path.name} → {category}/{dest_path.name}")
                    successful_ops.append(operation)
                else:
                    log_error(f"  ❌ Failed to move: {file_path.name}")
                    operation['error'] = 'Move operation failed'
                    failed_ops.append(operation)
                    
        except PermissionError:
            log_warning(f"  ⚠️  Permission denied: {file_path.name} (file may be in use)")
            failed_ops.append({
                'source': str(file_path),
                'error': 'Permission denied'
            })
        except Exception as e:
            log_error(f"  ❌ Error processing {file_path.name}: {str(e)}")
            failed_ops.append({
                'source': str(file_path),
                'error': str(e)
            })
    
    # Summary
    print("\n" + "="*80)
    if dry_run:
        log_info(f"DRY RUN COMPLETE: Would organize {len(successful_ops)} files")
        if failed_ops:
            log_warning(f"Would skip {len(failed_ops)} files due to errors")
        log_info("Run with --apply flag to actually move files")
    else:
        log_success(f"ORGANIZATION COMPLETE: {len(successful_ops)} files organized")
        if failed_ops:
            log_warning(f"{len(failed_ops)} files skipped due to errors")
    print("="*80 + "\n")
    
    return successful_ops, failed_ops


def organize(source_path: str, dry_run: bool = True) -> Dict:
    """
    Main entry point for organizing files.
    
    Args:
        source_path: Path to directory to organize
        dry_run: If True, only simulate changes
        
    Returns:
        Dictionary containing operation results
    """
    successful, failed = organize_files(source_path, dry_run)
    
    return {
        'success': True,
        'dry_run': dry_run,
        'operations': successful,
        'failed': failed,
        'total_files': len(successful) + len(failed),
        'successful_count': len(successful),
        'failed_count': len(failed)
    }
