"""
Unit tests for organizer module

Tests file organization functionality including:
- File categorization
- Conflict handling
- Dry-run mode
- Safe file operations
"""

import pytest
from pathlib import Path
import json
from src.organizer import (
    load_categories,
    scan_directory,
    organize_files,
    organize
)
from src.utils import get_category


@pytest.fixture
def temp_test_dir(tmp_path):
    """Create a temporary test directory with sample files."""
    # Create test files
    (tmp_path / "image1.jpg").touch()
    (tmp_path / "image2.png").touch()
    (tmp_path / "document.pdf").touch()
    (tmp_path / "notes.txt").touch()
    (tmp_path / "video.mp4").touch()
    (tmp_path / "song.mp3").touch()
    (tmp_path / "archive.zip").touch()
    (tmp_path / "script.py").touch()
    (tmp_path / "unknown.xyz").touch()
    
    # Create a hidden file
    (tmp_path / ".hidden").touch()
    
    # Create a subdirectory (should be skipped)
    (tmp_path / "subfolder").mkdir()
    (tmp_path / "subfolder" / "nested.txt").touch()
    
    return tmp_path


@pytest.fixture
def categories():
    """Load file categories from config."""
    return load_categories()


def test_load_categories():
    """Test loading categories from config file."""
    categories = load_categories()
    
    assert isinstance(categories, dict)
    assert "Images" in categories
    assert "Videos" in categories
    assert "Documents" in categories
    assert "Audio" in categories
    assert "Archives" in categories
    assert "Code" in categories
    
    # Check that categories have extensions
    assert ".jpg" in categories["Images"]["extensions"]
    assert ".mp4" in categories["Videos"]["extensions"]
    assert ".pdf" in categories["Documents"]["extensions"]


def test_get_category(categories):
    """Test file category determination."""
    assert get_category(".jpg", categories) == "Images"
    assert get_category(".png", categories) == "Images"
    assert get_category(".mp4", categories) == "Videos"
    assert get_category(".pdf", categories) == "Documents"
    assert get_category(".txt", categories) == "Documents"
    assert get_category(".mp3", categories) == "Audio"
    assert get_category(".zip", categories) == "Archives"
    assert get_category(".py", categories) == "Code"
    assert get_category(".xyz", categories) == "Others"
    assert get_category("", categories) == "Others"


def test_scan_directory(temp_test_dir):
    """Test directory scanning."""
    files = scan_directory(str(temp_test_dir))
    
    # Should find 9 files (excluding hidden and subdirectory)
    assert len(files) == 9
    
    # All should be Path objects
    assert all(isinstance(f, Path) for f in files)
    
    # All should be files, not directories
    assert all(f.is_file() for f in files)
    
    # Should not include hidden files by default
    filenames = [f.name for f in files]
    assert ".hidden" not in filenames


def test_scan_directory_with_hidden(temp_test_dir):
    """Test directory scanning including hidden files."""
    files = scan_directory(str(temp_test_dir), skip_hidden=False)
    
    # Should find 10 files (including hidden)
    assert len(files) == 10
    
    filenames = [f.name for f in files]
    assert ".hidden" in filenames


def test_organize_dry_run(temp_test_dir):
    """Test file organization in dry-run mode."""
    successful, failed = organize_files(str(temp_test_dir), dry_run=True)
    
    # Should categorize files
    assert len(successful) > 0
    assert len(failed) == 0
    
    # Verify no actual changes were made
    files = list(temp_test_dir.glob("*"))
    file_names = [f.name for f in files if f.is_file()]
    
    # Original files should still be in root
    assert "image1.jpg" in file_names
    assert "document.pdf" in file_names
    
    # Category folders should not be created in dry-run
    assert not (temp_test_dir / "Images").exists()
    assert not (temp_test_dir / "Documents").exists()
    
    # Check operation details
    categories_found = set(op['category'] for op in successful)
    assert "Images" in categories_found
    assert "Documents" in categories_found
    assert "Videos" in categories_found


def test_organize_apply(temp_test_dir):
    """Test file organization with apply mode."""
    successful, failed = organize_files(str(temp_test_dir), dry_run=False)
    
    # Should categorize files
    assert len(successful) > 0
    assert len(failed) == 0
    
    # Category folders should be created
    assert (temp_test_dir / "Images").exists()
    assert (temp_test_dir / "Documents").exists()
    assert (temp_test_dir / "Videos").exists()
    assert (temp_test_dir / "Audio").exists()
    assert (temp_test_dir / "Archives").exists()
    assert (temp_test_dir / "Code").exists()
    assert (temp_test_dir / "Others").exists()
    
    # Files should be moved to correct categories
    assert (temp_test_dir / "Images" / "image1.jpg").exists()
    assert (temp_test_dir / "Images" / "image2.png").exists()
    assert (temp_test_dir / "Documents" / "document.pdf").exists()
    assert (temp_test_dir / "Documents" / "notes.txt").exists()
    assert (temp_test_dir / "Videos" / "video.mp4").exists()
    assert (temp_test_dir / "Audio" / "song.mp3").exists()
    assert (temp_test_dir / "Archives" / "archive.zip").exists()
    assert (temp_test_dir / "Code" / "script.py").exists()
    assert (temp_test_dir / "Others" / "unknown.xyz").exists()
    
    # Original files should not be in root
    root_files = [f.name for f in temp_test_dir.glob("*") if f.is_file()]
    assert "image1.jpg" not in root_files
    assert "document.pdf" not in root_files


def test_organize_function(temp_test_dir):
    """Test the main organize function."""
    result = organize(str(temp_test_dir), dry_run=True)
    
    assert result['success'] is True
    assert result['dry_run'] is True
    assert result['total_files'] > 0
    assert result['successful_count'] > 0
    assert result['failed_count'] == 0
    assert isinstance(result['operations'], list)


def test_organize_conflict_handling(temp_test_dir):
    """Test filename conflict resolution."""
    # Create conflict scenario
    images_dir = temp_test_dir / "Images"
    images_dir.mkdir()
    
    # Create a file that would conflict
    (images_dir / "image1.jpg").write_text("existing")
    
    # Organize should handle the conflict
    successful, failed = organize_files(str(temp_test_dir), dry_run=False)
    
    # Both files should exist with different names
    assert (images_dir / "image1.jpg").exists()
    assert (images_dir / "image1_1.jpg").exists()
    
    # Content should be preserved
    assert (images_dir / "image1.jpg").read_text() == "existing"


def test_organize_empty_directory(tmp_path):
    """Test organizing an empty directory."""
    successful, failed = organize_files(str(tmp_path), dry_run=True)
    
    assert len(successful) == 0
    assert len(failed) == 0


def test_organize_nonexistent_directory():
    """Test organizing a non-existent directory."""
    successful, failed = organize_files("/nonexistent/path", dry_run=True)
    
    assert len(successful) == 0
    assert len(failed) == 0


def test_operation_structure(temp_test_dir):
    """Test that operations have correct structure."""
    successful, failed = organize_files(str(temp_test_dir), dry_run=True)
    
    for op in successful:
        assert 'source' in op
        assert 'destination' in op
        assert 'category' in op
        assert 'hash' in op
        assert 'size' in op
        assert 'extension' in op
        
        # Paths should be strings
        assert isinstance(op['source'], str)
        assert isinstance(op['destination'], str)
        assert isinstance(op['category'], str)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
