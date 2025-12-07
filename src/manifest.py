"""
Manifest Management Module

This module handles creation, storage, and application of operation manifests
for undo functionality.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from src.utils import safe_move, hash_file, log_info, log_warning, log_error, log_success


class ManifestManager:
    """Manages operation manifests for undo functionality."""
    
    def __init__(self, manifest_dir: str = "manifests"):
        """
        Initialize ManifestManager.
        
        Args:
            manifest_dir: Directory to store manifest files
        """
        self.manifest_dir = Path(manifest_dir)
        self.manifest_dir.mkdir(exist_ok=True)
    
    def generate_manifest_path(self) -> Path:
        """Generate a unique manifest filename with timestamp."""
        timestamp = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
        return self.manifest_dir / f"manifest_{timestamp}.json"
    
    def write_manifest(
        self,
        operations: List[Dict],
        operation_type: str,
        source_path: str,
        metadata: Optional[Dict] = None
    ) -> str:
        """
        Write operations to a manifest file.
        
        Args:
            operations: List of operation dictionaries
            operation_type: Type of operation ('organize' or 'rename')
            source_path: Source path of the operation
            metadata: Additional metadata to include
            
        Returns:
            Path to created manifest file
        """
        manifest_path = self.generate_manifest_path()
        
        manifest_data = {
            'version': '1.0',
            'timestamp': datetime.now().isoformat(),
            'operation_type': operation_type,
            'source_path': str(source_path),
            'operations': operations,
            'total_operations': len(operations),
            'metadata': metadata or {}
        }
        
        try:
            with open(manifest_path, 'w', encoding='utf-8') as f:
                json.dump(manifest_data, f, indent=2, ensure_ascii=False)
            
            log_success(f"Manifest saved: {manifest_path}")
            return str(manifest_path)
            
        except Exception as e:
            log_error(f"Failed to write manifest: {str(e)}")
            return ""
    
    def load_manifest(self, manifest_path: str) -> Optional[Dict]:
        """
        Load manifest from file.
        
        Args:
            manifest_path: Path to manifest file
            
        Returns:
            Manifest data dictionary or None if failed
        """
        try:
            with open(manifest_path, 'r', encoding='utf-8') as f:
                manifest = json.load(f)
            
            # Validate manifest structure
            required_keys = ['version', 'timestamp', 'operation_type', 'operations']
            for key in required_keys:
                if key not in manifest:
                    log_error(f"Invalid manifest: missing '{key}' field")
                    return None
            
            return manifest
            
        except FileNotFoundError:
            log_error(f"Manifest file not found: {manifest_path}")
            return None
        except json.JSONDecodeError as e:
            log_error(f"Invalid JSON in manifest: {str(e)}")
            return None
        except Exception as e:
            log_error(f"Failed to load manifest: {str(e)}")
            return None
    
    def undo_manifest(self, manifest_path: str, verify_hash: bool = True) -> Dict:
        """
        Undo operations from a manifest file.
        
        Args:
            manifest_path: Path to manifest file
            verify_hash: Whether to verify file hashes before undo
            
        Returns:
            Dictionary with undo results
        """
        log_info(f"Loading manifest: {manifest_path}")
        
        manifest = self.load_manifest(manifest_path)
        
        if not manifest:
            return {
                'success': False,
                'error': 'Failed to load manifest',
                'restored': 0,
                'failed': 0
            }
        
        log_info(f"Manifest loaded: {manifest['operation_type']} operation from {manifest['timestamp']}")
        log_info(f"Total operations to undo: {len(manifest['operations'])}")
        print()
        
        successful = []
        failed = []
        
        # Reverse the operations to undo in correct order
        operations = list(reversed(manifest['operations']))
        
        for op in operations:
            try:
                source = op.get('destination') or op.get('source')
                dest = op.get('source')
                
                if not source or not dest:
                    log_error(f"  ✗ Invalid operation data")
                    failed.append(op)
                    continue
                
                source_path = Path(source)
                dest_path = Path(dest)
                
                # Check if source file exists
                if not source_path.exists():
                    log_warning(f"  ⚠️  File not found (may have been moved): {source_path.name}")
                    failed.append({**op, 'error': 'File not found'})
                    continue
                
                # Verify hash if requested
                if verify_hash and 'hash' in op and op['hash'] != 'dry_run':
                    current_hash = hash_file(str(source_path))
                    if current_hash != op['hash']:
                        log_warning(f"  ⚠️  Hash mismatch (file may have been modified): {source_path.name}")
                        # Continue anyway but log warning
                
                # Create destination directory if needed
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                
                # Perform undo move
                success = safe_move(str(source_path), str(dest_path))
                
                if success:
                    log_success(f"  ✓ Restored: {source_path.name} → {dest_path.name}")
                    successful.append(op)
                else:
                    log_error(f"  ✗ Failed to restore: {source_path.name}")
                    failed.append({**op, 'error': 'Move failed'})
                    
            except PermissionError:
                log_warning(f"  ⚠️  Permission denied: {op.get('old_name', 'unknown')}")
                failed.append({**op, 'error': 'Permission denied'})
            except Exception as e:
                log_error(f"  ✗ Error: {str(e)}")
                failed.append({**op, 'error': str(e)})
        
        # Summary
        print("\n" + "="*80)
        log_success(f"UNDO COMPLETE: {len(successful)} operations restored")
        if failed:
            log_warning(f"{len(failed)} operations failed")
        print("="*80 + "\n")
        
        return {
            'success': True,
            'restored': len(successful),
            'failed': len(failed),
            'total': len(operations),
            'manifest_path': manifest_path,
            'operation_type': manifest['operation_type']
        }
    
    def list_manifests(self) -> List[Dict]:
        """
        List all available manifest files.
        
        Returns:
            List of manifest information dictionaries
        """
        manifests = []
        
        for manifest_file in sorted(self.manifest_dir.glob("manifest_*.json"), reverse=True):
            try:
                manifest = self.load_manifest(str(manifest_file))
                if manifest:
                    manifests.append({
                        'path': str(manifest_file),
                        'filename': manifest_file.name,
                        'timestamp': manifest['timestamp'],
                        'operation_type': manifest['operation_type'],
                        'total_operations': manifest['total_operations'],
                        'source_path': manifest.get('source_path', 'unknown')
                    })
            except Exception as e:
                log_warning(f"Could not read manifest {manifest_file.name}: {str(e)}")
        
        return manifests


def write_manifest(operations: List[Dict], operation_type: str, source_path: str) -> str:
    """
    Convenience function to write a manifest.
    
    Args:
        operations: List of operations
        operation_type: Type of operation
        source_path: Source path
        
    Returns:
        Path to manifest file
    """
    manager = ManifestManager()
    return manager.write_manifest(operations, operation_type, source_path)


def load_manifest(manifest_path: str) -> Optional[Dict]:
    """
    Convenience function to load a manifest.
    
    Args:
        manifest_path: Path to manifest file
        
    Returns:
        Manifest data or None
    """
    manager = ManifestManager()
    return manager.load_manifest(manifest_path)


def undo_manifest(manifest_path: str) -> Dict:
    """
    Convenience function to undo a manifest.
    
    Args:
        manifest_path: Path to manifest file
        
    Returns:
        Undo results dictionary
    """
    manager = ManifestManager()
    return manager.undo_manifest(manifest_path)


def list_manifests() -> List[Dict]:
    """
    Convenience function to list all manifests.
    
    Returns:
        List of manifest information
    """
    manager = ManifestManager()
    return manager.list_manifests()
