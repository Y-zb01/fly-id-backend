"""数据库初始化与迁移"""
import os
import logging
from database import get_connection, get_db

logger = logging.getLogger(__name__)


def init_db() -> None:
    """创建所有表并执行迁移"""
    with get_db() as conn:
        # 核心表：识别记录
        conn.execute("""
            CREATE TABLE IF NOT EXISTS recognitions (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                species         TEXT    NOT NULL,
                confidence      REAL    NOT NULL,
                image_path      TEXT    NOT NULL,
                thumbnail_path  TEXT,
                scientific_name TEXT,
                threat_level    TEXT,
                created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 物种知识表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS species_info (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                species_name    TEXT    NOT NULL UNIQUE,
                scientific_name TEXT    NOT NULL,
                common_names    TEXT,
                description     TEXT,
                habitat         TEXT,
                host_plants     TEXT,
                damage_symptoms TEXT,
                control_measures TEXT,
                threat_level    TEXT    DEFAULT 'medium',
                created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 迁移：为已有 recognitions 表添加新列（兼容已有数据库）
        _migrate_column(conn, "recognitions", "thumbnail_path", "TEXT")
        _migrate_column(conn, "recognitions", "scientific_name", "TEXT")
        _migrate_column(conn, "recognitions", "threat_level", "TEXT")

        conn.commit()

    logger.info("数据库初始化完成")

    # 同步物种知识到数据库
    _sync_species_knowledge()


def _migrate_column(conn, table: str, column: str, col_type: str) -> None:
    """如果列不存在则添加（SQLite 不支持 IF NOT EXISTS for ALTER TABLE）"""
    try:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_type}")
        logger.info(f"数据库迁移: {table}.{column} 列已添加")
    except Exception:
        pass  # 列已存在


def _sync_species_knowledge() -> None:
    """将代码中的物种知识同步到数据库"""
    from data.species_knowledge import SPECIES_KNOWLEDGE
    import json

    with get_db() as conn:
        for name, info in SPECIES_KNOWLEDGE.items():
            if name == "未识别到实蝇" or not info.get("scientific_name"):
                continue
            conn.execute("""
                INSERT OR REPLACE INTO species_info
                    (species_name, scientific_name, common_names, description,
                     habitat, host_plants, damage_symptoms, control_measures, threat_level)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                name,
                info["scientific_name"],
                json.dumps(info.get("common_names", []), ensure_ascii=False),
                info.get("description", ""),
                info.get("habitat", ""),
                info.get("host_plants", ""),
                info.get("damage_symptoms", ""),
                info.get("control_measures", ""),
                info.get("threat_level", "medium"),
            ))
        conn.commit()
    logger.info("物种知识已同步到数据库")


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    init_db()
    print("数据库初始化完成")
