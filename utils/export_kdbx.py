"""
KeePass .kdbx export для Secure Pass Pro
KeePass .kdbx export for Secure Pass Pro

pykeepass (pip install pykeepass) → настоящий зашифрованный .kdbx
Без pykeepass → KeePass XML fallback (импортируется любым KeePass-совместимым приложением)

ПРЕДУПРЕЖДЕНИЕ: XML-файл содержит пароли в открытом виде. Удалите после импорта.
"""
import os, xml.etree.ElementTree as ET
from typing import List, Dict, Any
from utils.logger import get_logger

logger = get_logger("export_kdbx")

try:
    from pykeepass import create_database
    PYKEEPASS_AVAILABLE = True
except ImportError:
    PYKEEPASS_AVAILABLE = False


def export_kdbx(data: List[Dict[str, Any]], file_path: str, db_password: str = "") -> bool:
    """
    Export to encrypted .kdbx (requires pykeepass).
    Экспорт в зашифрованный .kdbx (требуется pykeepass).
    """
    if not PYKEEPASS_AVAILABLE:
        xml_path = file_path.replace(".kdbx", ".keepass.xml")
        logger.warning(f"pykeepass not installed — falling back to XML: {xml_path}")
        return export_keepass_xml(data, xml_path)
    try:
        kp = create_database(file_path, password=db_password or None)
        root_group = kp.root_group
        cat_groups: Dict[str, Any] = {}
        for rec in data:
            label    = str(rec.get("label",    "") or "Untitled")
            password = str(rec.get("password", "") or "")
            notes    = str(rec.get("notes",    "") or "")
            url      = str(rec.get("url",      "") or "")
            username = str(rec.get("username", "") or "") or str(rec.get("email", "") or "")
            email    = str(rec.get("email",    "") or "")
            category = str(rec.get("category", "") or "").strip()
            is_fav   = bool(rec.get("favorite", rec.get("is_favorite", 0)))

            if category:
                if category not in cat_groups:
                    cat_groups[category] = kp.add_group(root_group, category)
                grp = cat_groups[category]
            else:
                grp = root_group

            entry = kp.add_entry(grp, title=label, username=username,
                                 password=password, url=url,
                                 notes=(f"Email: {email}\n{notes}".strip() if email else notes))
            if is_fav:
                try:
                    entry.tags = ["Favorite"]
                except AttributeError:
                    logger.debug("Entry.tags not supported in this pykeepass version")
        kp.save()
        logger.info(f"KDBX exported: {file_path} ({len(data)} records)")
        return True
    except (OSError, ValueError, TypeError, RuntimeError, MemoryError) as e:
        logger.error(f"KDBX export error: {e}")
        return False


def export_keepass_xml(data: List[Dict[str, Any]], file_path: str) -> bool:
    """
    Export to KeePass XML (no encryption, no extra deps).
    Экспорт в KeePass XML (без шифрования, без зависимостей).
    Importable by KeePass 2+, Bitwarden, 1Password.
    """
    try:
        root = ET.Element("KeePassFile")
        meta = ET.SubElement(root, "Meta")
        ET.SubElement(meta, "Generator").text = "Secure Pass Pro v4"
        ET.SubElement(meta, "DatabaseName").text = "Secure Pass Pro Export"

        db_root = ET.SubElement(ET.SubElement(root, "Root"), "Group")
        ET.SubElement(db_root, "Name").text = "Secure Pass Pro"

        cat_groups: Dict[str, ET.Element] = {}

        for rec in data:
            label    = str(rec.get("label",    "") or "Untitled")
            password = str(rec.get("password", "") or "")
            notes    = str(rec.get("notes",    "") or "")
            url      = str(rec.get("url",      "") or "")
            username = str(rec.get("username", "") or "") or str(rec.get("email", "") or "")
            email    = str(rec.get("email",    "") or "")
            category = str(rec.get("category", "") or "").strip()
            is_fav   = bool(rec.get("favorite", rec.get("is_favorite", 0)))
            created  = str(rec.get("created",  "") or "")

            if category:
                if category not in cat_groups:
                    g = ET.SubElement(db_root, "Group")
                    ET.SubElement(g, "Name").text = category
                    cat_groups[category] = g
                parent = cat_groups[category]
            else:
                parent = db_root

            entry = ET.SubElement(parent, "Entry")

            def s(key: str, val: str):
                st = ET.SubElement(entry, "String")
                ET.SubElement(st, "Key").text = key
                ET.SubElement(st, "Value").text = val

            s("Title",    label)
            s("UserName", username)
            s("Password", password)
            s("URL",      url)
            full_notes = "\n".join(filter(None, [
                "[Favorite]" if is_fav else "",
                f"Email: {email}" if email else "",
                notes,
            ])).strip()
            s("Notes", full_notes)

            if created:
                times = ET.SubElement(entry, "Times")
                ET.SubElement(times, "CreationTime").text = created

        tree = ET.ElementTree(root)
        try: ET.indent(tree, space="    ")
        except AttributeError:
            pass  # Python < 3.9 — ast.unparse not available
        with open(file_path, "wb") as f:
            tree.write(f, encoding="utf-8", xml_declaration=True)

        logger.info(f"KeePass XML exported: {file_path} ({len(data)} records)")
        return True
    except (OSError, IOError, ValueError) as e:
        logger.error(f"KeePass XML export error: {e}")
        return False


__all__ = ["export_kdbx", "export_keepass_xml", "PYKEEPASS_AVAILABLE"]
