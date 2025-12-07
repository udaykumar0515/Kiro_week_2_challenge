"""
Unit tests for renamer module

Tests batch renaming functionality including:
- Sequential numbering
- Date-based naming
- Find and replace
- Preview mode
"""

import pytest
from pathlib import Path
from datetime import datetime
from src.renamer import (
    generate_sequential_name,
    generate_date_name,
    find_and_replace,
    preview_rename,
    rename_files,
    rename
)


@pytest.fixture
def temp_files(tmp_path):
    """Create temporary files for testing."""
    files = [
        "photo1.jpg",
        "photo2.jpg",
        "photo3.jpg",
        "IMG_001.png",
        "IMG_002.png",
        "document.pdf",
        "notes.txt",
        "video.mp4"
    ]
    
    for filename in files:
        (tmp_path / filename).touch()
    
    return tmp_path


def test_generate_sequential_name():
    """Test sequential name generation."""
    # With {num} placeholder
    assert generate_sequential_name("photo_{num}", 1, ".jpg") == "photo_001.jpg"
    assert generate_sequential_name("photo_{num}", 42, ".jpg") == "photo_042.jpg"
    assert generate_sequential_name("photo_{num}", 999, ".jpg") == "photo_999.jpg"
    
    # With {n} placeholder
    assert generate_sequential_name("file_{n}", 1, ".txt") == "file_1.txt"
    assert generate_sequential_name("file_{n}", 42, ".txt") == "file_42.txt"
    
    # Without placeholder
    assert generate_sequential_name("photo", 1, ".jpg") == "photo_001.jpg"
    assert generate_sequential_name("photo", 10, ".jpg") == "photo_010.jpg"


def test_generate_date_name():
    """Test date-based name generation."""
    test_date = datetime(2025, 12, 7)
    
    # With {date} placeholder
    result = generate_date_name("report_{date}", 1, ".pdf", test_date)
    assert result == "report_2025_12_07.pdf"
    
    # Second file gets index
    result = generate_date_name("report_{date}", 2, ".pdf", test_date)
    assert result == "report_2025_12_07_2.pdf"
    
    # Without placeholder
    result = generate_date_name("report", 1, ".pdf", test_date)
    assert result == "report_2025_12_07.pdf"


def test_find_and_replace():
    """Test find and replace in filenames."""
    assert find_and_replace("old_file.txt", "old", "new") == "new_file.txt"
    assert find_and_replace("photo_IMG.jpg", "IMG", "vacation") == "photo_vacation.jpg"
    assert find_and_replace("test.pdf", "x", "y") == "test.pdf"  # No match
    
    # Multiple occurrences
    assert find_and_replace("old_old_file.txt", "old", "new") == "new_new_file.txt"


def test_preview_rename_sequential(temp_files):
    """Test preview rename with sequential numbering."""
    operations = preview_rename(
        source_path=str(temp_files),
        pattern="image_{num}",
        filter_pattern="*.jpg"
    )
    
    # Should find 3 jpg files
    assert len(operations) == 3
    
    # Check sequential naming
    new_names = [op['new_name'] for op in operations]
    assert "image_001.jpg" in new_names
    assert "image_002.jpg" in new_names
    assert "image_003.jpg" in new_names
    
    # All operations should be marked as changed
    assert all(op['changed'] for op in operations)


def test_preview_rename_date(temp_files):
    """Test preview rename with date pattern."""
    operations = preview_rename(
        source_path=str(temp_files),
        pattern="photo_{date}",
        filter_pattern="*.jpg"
    )
    
    assert len(operations) == 3
    
    # All should have date in name
    for op in operations:
        assert "_2025_" in op['new_name']
        assert op['new_name'].endswith('.jpg')


def test_preview_rename_find_replace(temp_files):
    """Test preview rename with find and replace."""
    operations = preview_rename(
        source_path=str(temp_files),
        find="photo",
        replace="image"
    )
    
    # Should affect files with "photo" in name
    changed_ops = [op for op in operations if op['changed']]
    assert len(changed_ops) > 0
    
    for op in changed_ops:
        assert "photo" in op['old_name']
        assert "image" in op['new_name']
        assert "photo" not in op['new_name']


def test_preview_rename_filter(temp_files):
    """Test file filtering in preview."""
    # Only JPG files
    jpg_ops = preview_rename(
        source_path=str(temp_files),
        pattern="filtered_{num}",
        filter_pattern="*.jpg"
    )
    assert all(op['new_name'].endswith('.jpg') for op in jpg_ops)
    
    # Only PNG files
    png_ops = preview_rename(
        source_path=str(temp_files),
        pattern="filtered_{num}",
        filter_pattern="*.png"
    )
    assert all(op['new_name'].endswith('.png') for op in png_ops)
    
    # All files
    all_ops = preview_rename(
        source_path=str(temp_files),
        pattern="filtered_{num}",
        filter_pattern="*"
    )
    assert len(all_ops) == 8


def test_rename_dry_run(temp_files):
    """Test batch rename in dry-run mode."""
    successful, failed = rename_files(
        source_path=str(temp_files),
        pattern="renamed_{num}",
        dry_run=True
    )
    
    assert len(successful) > 0
    assert len(failed) == 0
    
    # Files should not actually be renamed
    assert (temp_files / "photo1.jpg").exists()
    assert not (temp_files / "renamed_001.jpg").exists()


def test_rename_apply(temp_files):
    """Test batch rename with apply mode."""
    successful, failed = rename_files(
        source_path=str(temp_files),
        pattern="renamed_{num}",
        filter_pattern="*.jpg",
        dry_run=False
    )
    
    assert len(successful) == 3  # 3 jpg files
    assert len(failed) == 0
    
    # Files should be renamed
    assert (temp_files / "renamed_001.jpg").exists()
    assert (temp_files / "renamed_002.jpg").exists()
    assert (temp_files / "renamed_003.jpg").exists()
    
    # Original files should not exist
    assert not (temp_files / "photo1.jpg").exists()
    assert not (temp_files / "photo2.jpg").exists()


def test_rename_find_replace_apply(temp_files):
    """Test find-replace rename with apply."""
    successful, failed = rename_files(
        source_path=str(temp_files),
        find="photo",
        replace="image",
        dry_run=False
    )
    
    assert len(successful) > 0
    
    # Files with "photo" should be renamed to "image"
    assert (temp_files / "image1.jpg").exists()
    assert (temp_files / "image2.jpg").exists()
    assert (temp_files / "image3.jpg").exists()
    
    assert not (temp_files / "photo1.jpg").exists()


def test_rename_start_index(temp_files):
    """Test starting index for sequential numbering."""
    operations = preview_rename(
        source_path=str(temp_files),
        pattern="file_{num}",
        filter_pattern="*.jpg",
        start_index=10
    )
    
    new_names = [op['new_name'] for op in operations]
    assert "file_010.jpg" in new_names
    assert "file_011.jpg" in new_names
    assert "file_012.jpg" in new_names


def test_rename_conflict_handling(temp_files):
    """Test duplicate name handling."""
    # Create a scenario where names would conflict
    # Rename all files to same pattern
    operations = preview_rename(
        source_path=str(temp_files),
        pattern="same",
        filter_pattern="*.jpg"
    )
    
    # Should add suffixes to avoid conflicts
    new_names = [op['new_name'] for op in operations]
    assert len(set(new_names)) == len(new_names)  # All unique


def test_rename_function(temp_files):
    """Test the main rename function."""
    result = rename(
        source_path=str(temp_files),
        pattern="test_{num}",
        dry_run=True
    )
    
    assert result['success'] is True
    assert result['dry_run'] is True
    assert result['total_files'] > 0
    assert result['successful_count'] > 0
    assert isinstance(result['operations'], list)


def test_rename_empty_directory(tmp_path):
    """Test renaming in empty directory."""
    successful, failed = rename_files(
        source_path=str(tmp_path),
        pattern="test_{num}",
        dry_run=True
    )
    
    assert len(successful) == 0
    assert len(failed) == 0


def test_rename_no_matches(temp_files):
    """Test renaming with filter that matches nothing."""
    successful, failed = rename_files(
        source_path=str(temp_files),
        pattern="test_{num}",
        filter_pattern="*.xyz",
        dry_run=True
    )
    
    assert len(successful) == 0


def test_operation_structure(temp_files):
    """Test that operations have correct structure."""
    successful, failed = rename_files(
        source_path=str(temp_files),
        pattern="test_{num}",
        dry_run=True
    )
    
    for op in successful:
        assert 'source' in op
        assert 'destination' in op
        assert 'old_name' in op
        assert 'new_name' in op
        assert 'changed' in op
        
        assert isinstance(op['source'], str)
        assert isinstance(op['destination'], str)


def test_rename_preserves_extension(temp_files):
    """Test that file extensions are preserved."""
    successful, failed = rename_files(
        source_path=str(temp_files),
        pattern="newname_{num}",
        dry_run=False
    )
    
    # Check that extensions are preserved
    for op in successful:
        old_ext = Path(op['old_name']).suffix
        new_ext = Path(op['new_name']).suffix
        assert old_ext == new_ext


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
