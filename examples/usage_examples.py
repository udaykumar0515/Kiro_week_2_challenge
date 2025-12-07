"""
Usage Examples for Desktop Organizer & Batch Renamer

This file demonstrates various ways to use the organizer and renamer
programmatically (as a Python module) rather than through the CLI.
"""

from pathlib import Path
from src import organize, rename, write_manifest, undo_manifest, list_manifests


def example_1_organize_directory():
    """Example: Organize a directory (dry-run)."""
    print("=" * 80)
    print("EXAMPLE 1: Organize Directory (Dry-Run)")
    print("=" * 80)
    
    result = organize(
        source_path="C:\\Users\\Desktop",
        dry_run=True
    )
    
    print(f"\nResult: {result['successful_count']} files would be organized")
    print(f"Failed: {result['failed_count']}")
    

def example_2_organize_and_save_manifest():
    """Example: Organize and save manifest for undo."""
    print("=" * 80)
    print("EXAMPLE 2: Organize and Save Manifest")
    print("=" * 80)
    
    # Perform organization
    result = organize(
        source_path="C:\\Downloads",
        dry_run=False  # Actually apply changes
    )
    
    # Save manifest for undo
    if result['successful_count'] > 0:
        manifest_path = write_manifest(
            operations=result['operations'],
            operation_type='organize',
            source_path="C:\\Downloads"
        )
        print(f"\nManifest saved: {manifest_path}")
        print(f"To undo: python main.py --undo {manifest_path}")


def example_3_batch_rename_sequential():
    """Example: Batch rename with sequential numbers."""
    print("=" * 80)
    print("EXAMPLE 3: Batch Rename with Sequential Numbers")
    print("=" * 80)
    
    result = rename(
        source_path="C:\\Photos",
        pattern="vacation_{num}",
        filter_pattern="*.jpg",
        dry_run=True
    )
    
    print(f"\nWould rename {result['successful_count']} files")
    for op in result['operations'][:5]:  # Show first 5
        print(f"  {op['old_name']} → {op['new_name']}")


def example_4_batch_rename_date():
    """Example: Batch rename with date pattern."""
    print("=" * 80)
    print("EXAMPLE 4: Batch Rename with Date")
    print("=" * 80)
    
    result = rename(
        source_path="C:\\Documents",
        pattern="report_{date}",
        filter_pattern="*.pdf",
        dry_run=True
    )
    
    print(f"\nWould rename {result['successful_count']} files")


def example_5_find_replace():
    """Example: Find and replace in filenames."""
    print("=" * 80)
    print("EXAMPLE 5: Find and Replace in Filenames")
    print("=" * 80)
    
    result = rename(
        source_path="C:\\Projects",
        find="draft",
        replace="final",
        dry_run=True
    )
    
    print(f"\nWould rename {result['successful_count']} files")
    for op in result['operations']:
        if op['changed']:
            print(f"  {op['old_name']} → {op['new_name']}")


def example_6_undo_operation():
    """Example: Undo a previous operation."""
    print("=" * 80)
    print("EXAMPLE 6: Undo Operation")
    print("=" * 80)
    
    # First, list available manifests
    manifests = list_manifests()
    
    if not manifests:
        print("No manifests available to undo")
        return
    
    print(f"Found {len(manifests)} manifest(s)")
    
    # Show latest manifest
    latest = manifests[0]
    print(f"\nLatest manifest:")
    print(f"  File: {latest['filename']}")
    print(f"  Type: {latest['operation_type']}")
    print(f"  Operations: {latest['total_operations']}")
    
    # Undo (in real usage, you'd actually call this)
    # result = undo_manifest(latest['path'])
    print(f"\nTo undo: undo_manifest('{latest['path']}')")


def example_7_custom_workflow():
    """Example: Custom workflow - organize, then rename."""
    print("=" * 80)
    print("EXAMPLE 7: Custom Workflow")
    print("=" * 80)
    
    source = "C:\\Desktop"
    
    # Step 1: Organize files
    print("\nStep 1: Organizing files...")
    org_result = organize(source, dry_run=True)
    print(f"Would organize {org_result['successful_count']} files")
    
    # Step 2: Rename images
    print("\nStep 2: Renaming images...")
    images_path = str(Path(source) / "Images")
    rename_result = rename(
        source_path=images_path,
        pattern="desktop_image_{num}",
        filter_pattern="*.jpg",
        dry_run=True
    )
    print(f"Would rename {rename_result['successful_count']} images")


def example_8_programmatic_categorization():
    """Example: Check what category a file would be placed in."""
    print("=" * 80)
    print("EXAMPLE 8: File Categorization")
    print("=" * 80)
    
    from src.organizer import load_categories
    from src.utils import get_category
    
    categories = load_categories()
    
    test_files = [
        "photo.jpg",
        "video.mp4",
        "document.pdf",
        "song.mp3",
        "archive.zip",
        "script.py",
        "unknown.xyz"
    ]
    
    print("\nFile categorization:")
    for filename in test_files:
        ext = Path(filename).suffix
        category = get_category(ext, categories)
        emoji = categories.get(category, {}).get('color', '📁')
        print(f"  {emoji} {filename:20s} → {category}")


def example_9_hash_verification():
    """Example: Verify file integrity using hashes."""
    print("=" * 80)
    print("EXAMPLE 9: File Hash Verification")
    print("=" * 80)
    
    from src.utils import hash_file
    
    test_file = "example.txt"
    
    # Create test file
    Path(test_file).write_text("Hello, World!")
    
    # Calculate hash
    file_hash = hash_file(test_file)
    print(f"\nFile: {test_file}")
    print(f"SHA256: {file_hash}")
    
    # Cleanup
    Path(test_file).unlink()


if __name__ == '__main__':
    """Run examples (commented out - uncomment to use)."""
    
    print("Desktop Organizer & Batch Renamer - Usage Examples")
    print("=" * 80)
    print("\nThese examples demonstrate programmatic usage.")
    print("Uncomment the examples you want to run.\n")
    
    # Uncomment to run specific examples:
    # example_1_organize_directory()
    # example_2_organize_and_save_manifest()
    # example_3_batch_rename_sequential()
    # example_4_batch_rename_date()
    # example_5_find_replace()
    # example_6_undo_operation()
    # example_7_custom_workflow()
    example_8_programmatic_categorization()
    # example_9_hash_verification()
