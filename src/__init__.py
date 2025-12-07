"""
Desktop Organizer & Batch Renamer

A Python automation tool for organizing files and batch renaming.
"""

__version__ = "1.0.0"
__author__ = "Uday Kumar"

from src.organizer import organize
from src.renamer import rename
from src.manifest import write_manifest, load_manifest, undo_manifest, list_manifests

__all__ = [
    'organize',
    'rename',
    'write_manifest',
    'load_manifest',
    'undo_manifest',
    'list_manifests'
]
