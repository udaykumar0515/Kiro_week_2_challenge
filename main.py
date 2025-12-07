#!/usr/bin/env python3
"""
Desktop Organizer & Batch Renamer - Main CLI

Command-line interface for organizing files and batch renaming.

Author: Uday Kumar
Project: Kiro Week 2 Challenge - Lazy Automation
"""

import argparse
import sys
from pathlib import Path
from src.organizer import organize
from src.renamer import rename
from src.manifest import write_manifest, undo_manifest, list_manifests
from src.utils import (
    log_info, log_success, log_warning, log_error,
    print_header, confirm_action, Colors
)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Desktop Organizer & Batch Renamer - Automate file organization and renaming',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Organize desktop (dry-run)
  python main.py --source "C:\\Users\\YourName\\Desktop" --dry-run
  
  # Organize desktop (apply changes)
  python main.py --source "C:\\Users\\YourName\\Desktop" --apply
  
  # Batch rename with sequential numbers
  python main.py --source "C:\\Photos" --rename --pattern "vacation_{num}" --apply
  
  # Batch rename with date
  python main.py --source "C:\\Docs" --rename --pattern "report_{date}" --apply
  
  # Find and replace in filenames
  python main.py --source "C:\\Files" --rename --find "old" --replace "new" --apply
  
  # Undo an operation
  python main.py --undo manifests/manifest_2025_12_07_21_30_45.json
  
  # List all manifests
  python main.py --list-manifests
        """
    )
    
    # Main operation mode
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        '--undo',
        metavar='MANIFEST',
        help='Undo operations from manifest file'
    )
    mode_group.add_argument(
        '--list-manifests',
        action='store_true',
        help='List all available manifest files'
    )
    
    # Source path
    parser.add_argument(
        '--source',
        type=str,
        help='Source directory path to organize or rename files'
    )
    
    # Operation type
    parser.add_argument(
        '--rename',
        action='store_true',
        help='Enable batch rename mode (default: organize mode)'
    )
    
    # Dry run vs apply
    run_mode = parser.add_mutually_exclusive_group()
    run_mode.add_argument(
        '--dry-run',
        action='store_true',
        help='Preview changes without applying them (default)'
    )
    run_mode.add_argument(
        '--apply',
        action='store_true',
        help='Apply changes (USE WITH CAUTION)'
    )
    
    # Rename options
    rename_group = parser.add_argument_group('Rename Options')
    rename_group.add_argument(
        '--pattern',
        type=str,
        help='Rename pattern. Use {num} for sequential numbers, {date} for date'
    )
    rename_group.add_argument(
        '--find',
        type=str,
        help='String to find in filenames (for find-replace mode)'
    )
    rename_group.add_argument(
        '--replace',
        type=str,
        help='String to replace with (for find-replace mode)'
    )
    rename_group.add_argument(
        '--filter',
        type=str,
        default='*',
        help='Filter files by pattern (e.g., *.jpg, *.pdf)'
    )
    rename_group.add_argument(
        '--start-index',
        type=int,
        default=1,
        help='Starting index for sequential numbering (default: 1)'
    )
    
    # Additional options
    parser.add_argument(
        '--yes',
        '-y',
        action='store_true',
        help='Skip confirmation prompts'
    )
    parser.add_argument(
        '--verbose',
        '-v',
        action='store_true',
        help='Enable verbose output'
    )
    parser.add_argument(
        '--version',
        action='version',
        version='Desktop Organizer & Batch Renamer v1.0.0'
    )
    
    args = parser.parse_args()
    
    # Handle list-manifests mode
    if args.list_manifests:
        print_header("AVAILABLE MANIFESTS")
        manifests = list_manifests()
        
        if not manifests:
            log_warning("No manifests found")
            return 0
        
        for i, manifest in enumerate(manifests, 1):
            print(f"\n{Colors.BOLD}{i}. {manifest['filename']}{Colors.RESET}")
            print(f"   Timestamp: {manifest['timestamp']}")
            print(f"   Type: {manifest['operation_type']}")
            print(f"   Operations: {manifest['total_operations']}")
            print(f"   Source: {manifest['source_path']}")
            print(f"   Path: {manifest['path']}")
        
        print()
        return 0
    
    # Handle undo mode
    if args.undo:
        print_header("UNDO OPERATIONS")
        
        manifest_path = args.undo
        
        if not Path(manifest_path).exists():
            log_error(f"Manifest file not found: {manifest_path}")
            return 1
        
        log_warning("This will restore files to their previous state.")
        
        if not args.yes:
            if not confirm_action("Do you want to proceed with undo?"):
                log_info("Undo cancelled")
                return 0
        
        result = undo_manifest(manifest_path)
        
        if result['success']:
            log_success(f"Successfully restored {result['restored']} operations")
            return 0
        else:
            log_error("Undo failed")
            return 1
    
    # Validate source path for organize/rename operations
    if not args.source:
        log_error("--source argument is required for organize/rename operations")
        parser.print_help()
        return 1
    
    source_path = Path(args.source)
    
    if not source_path.exists():
        log_error(f"Source path does not exist: {args.source}")
        return 1
    
    if not source_path.is_dir():
        log_error(f"Source path must be a directory: {args.source}")
        return 1
    
    # Determine if dry-run (default) or apply
    dry_run = not args.apply
    
    # RENAME MODE
    if args.rename:
        print_header("BATCH RENAME")
        
        # Validate rename arguments
        has_pattern = args.pattern is not None
        has_find_replace = args.find is not None and args.replace is not None
        
        if not has_pattern and not has_find_replace:
            log_error("Rename mode requires either --pattern or both --find and --replace")
            return 1
        
        if has_pattern and has_find_replace:
            log_error("Cannot use both --pattern and --find/--replace at the same time")
            return 1
        
        # Confirm if applying changes
        if args.apply and not args.yes:
            log_warning(f"This will rename files in: {args.source}")
            if not confirm_action("Do you want to proceed?"):
                log_info("Operation cancelled")
                return 0
        
        # Perform rename
        result = rename(
            source_path=str(source_path),
            pattern=args.pattern,
            find=args.find,
            replace=args.replace,
            filter_pattern=args.filter,
            dry_run=dry_run
        )
        
        # Save manifest if changes were applied
        if args.apply and result['successful_count'] > 0:
            manifest_path = write_manifest(
                result['operations'],
                'rename',
                str(source_path)
            )
            if manifest_path:
                log_info(f"To undo: python main.py --undo {manifest_path}")
        
        return 0
    
    # ORGANIZE MODE
    else:
        print_header("FILE ORGANIZATION")
        
        # Confirm if applying changes
        if args.apply and not args.yes:
            log_warning(f"This will organize files in: {args.source}")
            log_info("Files will be moved into category folders (Images, Videos, Docs, etc.)")
            if not confirm_action("Do you want to proceed?"):
                log_info("Operation cancelled")
                return 0
        
        # Perform organization
        result = organize(
            source_path=str(source_path),
            dry_run=dry_run
        )
        
        # Save manifest if changes were applied
        if args.apply and result['successful_count'] > 0:
            manifest_path = write_manifest(
                result['operations'],
                'organize',
                str(source_path)
            )
            if manifest_path:
                log_info(f"To undo: python main.py --undo {manifest_path}")
        
        return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n")
        log_warning("Operation cancelled by user")
        sys.exit(130)
    except Exception as e:
        log_error(f"Unexpected error: {str(e)}")
        if '--verbose' in sys.argv or '-v' in sys.argv:
            import traceback
            traceback.print_exc()
        sys.exit(1)
