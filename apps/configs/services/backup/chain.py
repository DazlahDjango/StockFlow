from __future__ import annotations

from typing import Any

from apps.configs.constants import BackupType, ConfigDefaults
from apps.configs.exceptions import BackupChainBrokenError, BackupChainDepthExceededError, BackupChainError, BackupNotFoundError
from apps.configs.managers.backup import BackupChainLinkManager, BackupJobManager
from apps.configs.utils import now


def resolve_root(*, backup: Any) -> Any:
    if backup is None:
        raise BackupNotFoundError("Backup is required.")
    if backup.parent_backup_id is None:
        return backup
    if backup.root_backup_id is not None:
        manager = BackupJobManager()
        root = manager.filter(id=backup.root_backup_id).first()
        if root is None:
            raise BackupChainError(f"Root backup {backup.root_backup_id} not found for backup {backup.id}.")
        return root
    current = backup
    visited: set[int] = set()
    while current.parent_backup_id is not None:
        if current.id in visited:
            raise BackupChainBrokenError(f"Cycle detected in chain at backup {current.id}.")
        visited.add(current.id)
        parent = BackupJobManager().filter(id=current.parent_backup_id).first()
        if parent is None:
            raise BackupChainBrokenError(f"Parent backup {current.parent_backup_id} missing for backup {current.id}.")
        current = parent
    return current


def chain_depth(*, backup: Any) -> int:
    depth = 0
    current = backup
    visited: set[int] = set()
    while current is not None and current.parent_backup_id is not None:
        if current.id in visited:
            raise BackupChainBrokenError(f"Cycle detected in chain at backup {current.id}.")
        visited.add(current.id)
        current = BackupJobManager().filter(id=current.parent_backup_id).first()
        depth += 1
    return depth


def enforce_depth_limit(*, backup: Any, max_depth: int = ConfigDefaults.BACKUP_MAX_CHAIN_DEPTH) -> None:
    depth = chain_depth(backup=backup)
    if depth >= max_depth:
        raise BackupChainDepthExceededError(f"Chain depth {depth} would exceed maximum {max_depth}.")


def link_backup(*, backup: Any, parent: Any | None) -> Any:
    if backup is None:
        raise BackupNotFoundError("Backup is required to link.")
    manager = BackupChainLinkManager()
    backup_manager = BackupJobManager()
    if parent is None:
        sequence = 1
        depth = 0
        root_id = backup.id
        backup_manager.filter(id=backup.id).update(root_backup_id=backup.id, chain_sequence=sequence)
        existing = manager.by_root(root_id).by_child(backup.id).first()
        if existing is None:
            manager.add_link(root_backup_id=root_id, backup_id=backup.id, parent_backup_id=None, sequence=sequence, depth=depth)
        return manager.latest_for_root(root_id) if hasattr(manager, "latest_for_root") else manager.ordered_for_root(root_id).first()
    enforce_depth_limit(backup=parent)
    root = resolve_root(backup=parent)
    sequence = backup_manager.next_chain_sequence(root.id)
    depth = chain_depth(backup=parent) + 1
    backup_manager.filter(id=backup.id).update(parent_backup_id=parent.id, root_backup_id=root.id, chain_sequence=sequence)
    existing = manager.by_root(root.id).by_child(backup.id).first()
    if existing is None:
        manager.add_link(root_backup_id=root.id, backup_id=backup.id, parent_backup_id=parent.id, sequence=sequence, depth=depth)
    return manager.by_root(root.id).by_child(backup.id).first()


def parent_candidates(*, backup_type: str, scope: str, target_tenant_id: str = "") -> Any:
    manager = BackupJobManager()
    queryset = manager.usable_for_restore().by_scope(scope)
    if target_tenant_id:
        queryset = queryset.for_tenant(target_tenant_id)
    else:
        queryset = queryset.global_scope()
    if backup_type == BackupType.INCREMENTAL.value:
        return queryset.order_by("-completed_at", "-id").first()
    if backup_type == BackupType.DIFFERENTIAL.value:
        return queryset.by_type(BackupType.FULL.value).order_by("-completed_at", "-id").first()
    if backup_type == BackupType.SYNTHETIC.value:
        return queryset.by_type(BackupType.FULL.value).order_by("-completed_at", "-id").first()
    return None


def chain_for_restore(*, backup: Any) -> list[Any]:
    if backup is None:
        raise BackupNotFoundError("Backup is required.")
    manager = BackupJobManager()
    if backup.backup_type == BackupType.FULL.value:
        return [backup]
    if backup.backup_type == BackupType.DIFFERENTIAL.value:
        parent = parent_candidates(backup_type=BackupType.DIFFERENTIAL.value, scope=backup.scope, target_tenant_id=backup.target_tenant_id)
        if parent is None:
            raise BackupChainBrokenError("Differential backup has no base full backup.")
        return [parent, backup]
    if backup.backup_type == BackupType.INCREMENTAL.value:
        chain: list[Any] = []
        current = backup
        visited: set[int] = set()
        while current is not None:
            if current.id in visited:
                raise BackupChainBrokenError("Cycle detected resolving restore chain.")
            visited.add(current.id)
            chain.append(current)
            if current.backup_type == BackupType.FULL.value:
                break
            if current.parent_backup_id is None:
                raise BackupChainBrokenError(f"Incremental chain broken at backup {current.id}.")
            current = manager.filter(id=current.parent_backup_id).first()
        chain.reverse()
        return chain
    if backup.backup_type == BackupType.SYNTHETIC.value:
        return [backup]
    raise BackupChainError(f"Unsupported backup type for chain resolution: {backup.backup_type}.")


def validate_chain(*, backup: Any) -> dict[str, Any]:
    manager = BackupJobManager()
    chain = chain_for_restore(backup=backup)
    broken: list[int] = []
    missing_manifests: list[int] = []
    for member in chain:
        if not member.is_usable_for_restore():
            broken.append(member.id)
            continue
        manifests = list(__import__("apps.configs.managers.backup", fromlist=["BackupManifestManager"]).BackupManifestManager().by_backup(member.id).present())
        if not manifests:
            missing_manifests.append(member.id)
    root = chain[0] if chain else backup
    chain_links = list(__import__("apps.configs.managers.backup", fromlist=["BackupChainLinkManager"]).BackupChainLinkManager().by_root(root.id).ordered_for_root(root.id))
    link_state = __import__("apps.configs.managers.backup", fromlist=["BackupChainLinkManager"]).BackupChainLinkManager().validate_chain(root.id) if chain_links else {"intact": True, "broken_ids": [], "length": len(chain)}
    return {"backup_id": backup.id, "root_id": root.id, "chain_length": len(chain), "chain_ids": [member.id for member in chain], "broken_backups": broken, "missing_manifests": missing_manifests, "links": link_state, "intact": not broken and not missing_manifests and link_state.get("intact", True)}


def mark_chain_broken(*, root_backup_id: int, reason: str) -> int:
    manager = BackupChainLinkManager()
    return manager.by_root(root_backup_id).intact().update(is_intact=False, break_reason=reason)


def repair_chain_links(*, root_backup_id: int) -> dict[str, Any]:
    backup_manager = BackupJobManager()
    link_manager = BackupChainLinkManager()
    members = list(backup_manager.chain_for_root(root_backup_id).order_by("chain_sequence", "id"))
    link_manager.by_root(root_backup_id).delete()
    previous_id: int | None = None
    for index, member in enumerate(members, start=1):
        depth = 0 if index == 1 else 1
        link_manager.add_link(root_backup_id=root_backup_id, backup_id=member.id, parent_backup_id=previous_id, sequence=index, depth=depth)
        backup_manager.filter(id=member.id).update(root_backup_id=root_backup_id, chain_sequence=index)
        previous_id = member.id
    return {"root_backup_id": root_backup_id, "repaired_members": len(members)}


def chain_summary(*, root_backup_id: int) -> dict[str, Any]:
    backup_manager = BackupJobManager()
    link_manager = BackupChainLinkManager()
    members = list(backup_manager.chain_for_root(root_backup_id).order_by("chain_sequence", "id"))
    links = link_manager.by_root(root_backup_id).ordered_for_root(root_backup_id)
    return {"root_backup_id": root_backup_id, "member_count": len(members), "latest_backup_id": members[-1].id if members else None, "latest_completed_at": members[-1].completed_at if members else None, "intact": link_manager.validate_chain(root_backup_id).get("intact", True)}


def build_synthetic_chain(*, backup: Any) -> list[Any]:
    chain = chain_for_restore(backup=backup)
    if not chain:
        raise BackupChainError("Cannot build synthetic backup from an empty chain.")
    return chain


def earliest_chain_member(*, backup: Any) -> Any:
    chain = chain_for_restore(backup=backup)
    return chain[0] if chain else backup


def latest_chain_member(*, backup: Any) -> Any:
    chain = chain_for_restore(backup=backup)
    return chain[-1] if chain else backup


def chain_needs_consolidation(*, backup: Any, max_members: int = 20) -> bool:
    chain = chain_for_restore(backup=backup)
    return len(chain) >= max_members