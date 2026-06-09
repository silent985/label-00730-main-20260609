import sys
sys.path.insert(0, '.')
from app.core.database import SessionLocal
from app.models.game import Game

db = SessionLocal()
try:
    images = {
        "赛博朋克2077": "http://localhost:8000/static/images/cyberpunk_2077.jpg",
        "艾尔登法环": "http://localhost:8000/static/images/elden_ring.jpg",
        "荒野大镖客：救赎2": "http://localhost:8000/static/images/rdr2.jpg",
        "GTA5": "http://localhost:8000/static/images/gta5.jpg",
        "巫师3：狂猎": "http://localhost:8000/static/images/witcher3.jpg",
        "只狼：影逝二度": "http://localhost:8000/static/images/sekiro.jpg",
        "死亡搁浅": "http://localhost:8000/static/images/death_stranding.jpg",
        "战神：诸神黄昏": "http://localhost:8000/static/images/gow_ragnarok.jpg",
        "最终幻想16": "http://localhost:8000/static/images/ff16.jpg",
        "星露谷物语": "http://localhost:8000/static/images/stardew_valley.jpg"
    }
    
    for name, url in images.items():
        game = db.query(Game).filter(Game.name == name).first()
        if game:
            game.cover_image = url
            print(f"Updated {name}")
    
    db.commit()
    print("All games updated.")
except Exception as e:
    print(f"Error: {e}")
    db.rollback()
finally:
    db.close()
